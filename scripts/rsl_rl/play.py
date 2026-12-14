# Copyright (c) 2022-2026, The Isaac Lab Project Developers (https://github.com/isaac-sim/IsaacLab/blob/main/CONTRIBUTORS.md).
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

"""Script to play a checkpoint if an RL agent from RSL-RL."""

"""Launch Isaac Sim Simulator first."""

import argparse
import sys

from isaaclab.app import AppLauncher

# local imports
import cli_args  # isort: skip

# add argparse arguments
parser = argparse.ArgumentParser(description="Train an RL agent with RSL-RL.")
parser.add_argument("--video", action="store_true", default=False, help="Record videos during training.")
parser.add_argument("--video_length", type=int, default=200, help="Length of the recorded video (in steps).")
parser.add_argument("--action_stats", action="store_true", help="Report policy outputs and reaction-wheel torques.")
parser.add_argument(
    "--action_stats_steps", type=int, default=800, help="Maximum number of policy steps for action statistics."
)
parser.add_argument(
    "--disable_fabric", action="store_true", default=False, help="Disable fabric and use USD I/O operations."
)
parser.add_argument("--num_envs", type=int, default=None, help="Number of environments to simulate.")
parser.add_argument("--task", type=str, default=None, help="Name of the task.")
parser.add_argument(
    "--agent", type=str, default="rsl_rl_cfg_entry_point", help="Name of the RL agent configuration entry point."
)
parser.add_argument("--seed", type=int, default=None, help="Seed used for the environment")
parser.add_argument(
    "--use_pretrained_checkpoint",
    action="store_true",
    help="Use the pre-trained checkpoint from Nucleus.",
)
parser.add_argument("--real-time", action="store_true", default=False, help="Run in real-time, if possible.")
# append RSL-RL cli arguments
cli_args.add_rsl_rl_args(parser)
# append AppLauncher cli args
AppLauncher.add_app_launcher_args(parser)
# parse the arguments
args_cli, hydra_args = parser.parse_known_args()
if args_cli.action_stats and args_cli.action_stats_steps < 1:
    parser.error("--action_stats_steps must be positive when --action_stats is enabled.")
# always enable cameras to record video
if args_cli.video:
    args_cli.enable_cameras = True

# clear out sys.argv for Hydra
sys.argv = [sys.argv[0]] + hydra_args

# launch omniverse app
app_launcher = AppLauncher(args_cli)
simulation_app = app_launcher.app

"""Rest everything follows."""

import csv
import os
import time
from contextlib import contextmanager, nullcontext
from itertools import count
from pathlib import Path

import gymnasium as gym
import torch
from rsl_rl.runners import DistillationRunner, OnPolicyRunner

from isaaclab.envs import (
    DirectMARLEnv,
    DirectMARLEnvCfg,
    DirectRLEnvCfg,
    ManagerBasedRLEnvCfg,
    multi_agent_to_single_agent,
)
from isaaclab.utils.assets import retrieve_file_path
from isaaclab.utils.dict import print_dict

from isaaclab_rl.rsl_rl import RslRlBaseRunnerCfg, RslRlVecEnvWrapper, export_policy_as_jit, export_policy_as_onnx
from isaaclab_rl.utils.pretrained_checkpoint import get_published_pretrained_checkpoint

import isaaclab_tasks  # noqa: F401
from isaaclab_tasks.utils import get_checkpoint_path
from isaaclab_tasks.utils.hydra import hydra_task_config

import reaction_wheel_inverted_pendulum.tasks  # noqa: F401


@contextmanager
def open_action_trace(log_dir: str):
    """Create a CSV with a numbered suffix when the default name is already used."""
    for index in count():
        suffix = f"_{index}" if index else ""
        path = Path(log_dir) / f"action_trace{suffix}.csv"
        try:
            trace_file = path.open("x", newline="", encoding="utf-8")
        except FileExistsError:
            continue
        with trace_file:
            yield path, trace_file
        break


def print_action_stats(samples: list[torch.Tensor]) -> None:
    """Print summary statistics and a signed histogram for each sampled signal."""
    if not samples:
        print("[INFO] No action samples collected.")
        return

    labels = ("Raw policy output (unitless)", "Target torque (N·m)", "Applied torque (N·m)")
    values = torch.cat(samples, dim=0)
    probabilities = torch.tensor([0.05, 0.50, 0.95], dtype=values.dtype)
    print(f"\n[INFO] Action statistics: {len(samples)} policy steps, {values.shape[0]} samples per signal.")
    for label, signal in zip(labels, values.unbind(dim=-1)):
        p05, p50, p95 = torch.quantile(signal, probabilities).tolist()
        counts, edges = torch.histogram(signal, bins=10)
        print(
            f"\n{label}: mean={signal.mean():.5f}, std={signal.std(unbiased=False):.5f}, "
            f"min={signal.min():.5f}, p05={p05:.5f}, p50={p50:.5f}, p95={p95:.5f}, max={signal.max():.5f}"
        )
        for index, count in enumerate(counts.tolist()):
            right_bracket = "]" if index == len(counts) - 1 else ")"
            print(f"  [{edges[index]: .5f}, {edges[index + 1]: .5f}{right_bracket} {100 * count / signal.numel():6.2f}%")


@hydra_task_config(args_cli.task, args_cli.agent)
def main(env_cfg: ManagerBasedRLEnvCfg | DirectRLEnvCfg | DirectMARLEnvCfg, agent_cfg: RslRlBaseRunnerCfg):
    """Play with RSL-RL agent."""
    # grab task name for checkpoint path
    task_name = args_cli.task.split(":")[-1]
    train_task_name = task_name.replace("-Play", "")

    # override configurations with non-hydra CLI arguments
    agent_cfg: RslRlBaseRunnerCfg = cli_args.update_rsl_rl_cfg(agent_cfg, args_cli)
    env_cfg.scene.num_envs = args_cli.num_envs if args_cli.num_envs is not None else env_cfg.scene.num_envs

    # set the environment seed
    # note: certain randomizations occur in the environment initialization so we set the seed here
    env_cfg.seed = agent_cfg.seed
    env_cfg.sim.device = args_cli.device if args_cli.device is not None else env_cfg.sim.device

    # specify directory for logging experiments
    log_root_path = os.path.join("logs", "rsl_rl", agent_cfg.experiment_name)
    log_root_path = os.path.abspath(log_root_path)
    print(f"[INFO] Loading experiment from directory: {log_root_path}")
    if args_cli.use_pretrained_checkpoint:
        resume_path = get_published_pretrained_checkpoint("rsl_rl", train_task_name)
        if not resume_path:
            print("[INFO] Unfortunately a pre-trained checkpoint is currently unavailable for this task.")
            return
    elif args_cli.checkpoint:
        resume_path = retrieve_file_path(args_cli.checkpoint)
    else:
        resume_path = get_checkpoint_path(log_root_path, agent_cfg.load_run, agent_cfg.load_checkpoint)

    log_dir = os.path.dirname(resume_path)

    # set the log directory for the environment (works for all environment types)
    env_cfg.log_dir = log_dir

    # create isaac environment
    env = gym.make(args_cli.task, cfg=env_cfg, render_mode="rgb_array" if args_cli.video else None)

    # convert to single-agent instance if required by the RL algorithm
    if isinstance(env.unwrapped, DirectMARLEnv):
        env = multi_agent_to_single_agent(env)

    # wrap for video recording
    if args_cli.video:
        video_kwargs = {
            "video_folder": os.path.join(log_dir, "videos", "play"),
            "step_trigger": lambda step: step == 0,
            "video_length": args_cli.video_length,
            "disable_logger": True,
        }
        print("[INFO] Recording videos during training.")
        print_dict(video_kwargs, nesting=4)
        env = gym.wrappers.RecordVideo(env, **video_kwargs)

    # wrap around environment for rsl-rl
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)

    print(f"[INFO]: Loading model checkpoint from: {resume_path}")
    # load previously trained model
    if agent_cfg.class_name == "OnPolicyRunner":
        runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
    elif agent_cfg.class_name == "DistillationRunner":
        runner = DistillationRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
    else:
        raise ValueError(f"Unsupported runner class: {agent_cfg.class_name}")
    runner.load(resume_path)

    # obtain the trained policy for inference
    policy = runner.get_inference_policy(device=env.unwrapped.device)

    # extract the neural network module
    # we do this in a try-except to maintain backwards compatibility.
    try:
        # version 2.3 onwards
        policy_nn = runner.alg.policy
    except AttributeError:
        # version 2.2 and below
        policy_nn = runner.alg.actor_critic

    # extract the normalizer
    if hasattr(policy_nn, "actor_obs_normalizer"):
        normalizer = policy_nn.actor_obs_normalizer
    elif hasattr(policy_nn, "student_obs_normalizer"):
        normalizer = policy_nn.student_obs_normalizer
    else:
        normalizer = None

    # export policy to onnx/jit
    export_model_dir = os.path.join(os.path.dirname(resume_path), "exported")
    export_policy_as_jit(policy_nn, normalizer=normalizer, path=export_model_dir, filename="policy.pt")
    export_policy_as_onnx(policy_nn, normalizer=normalizer, path=export_model_dir, filename="policy.onnx")

    dt = env.unwrapped.step_dt

    action_samples = []
    if args_cli.action_stats:
        asset = env.unwrapped.scene["reaction_wheel_inverted_pendulum"]
        pendulum_joint_id = asset.find_joints("joint1")[0][0]
        wheel_joint_id = asset.find_joints("joint2")[0][0]

    # reset environment
    obs = env.get_observations()
    timestep = 0
    trace_context = open_action_trace(log_dir) if args_cli.action_stats else nullcontext((None, None))
    with trace_context as (trace_path, trace_file):
        trace_writer = None
        if trace_file is not None:
            trace_writer = csv.writer(trace_file)
            trace_writer.writerow(
                (
                    "step", "time_s", "env_id", "raw_action",
                    "target_torque_nm", "applied_torque_nm", "wheel_velocity_rad_s", "joint1_position_rad",
                )
            )
            trace_file.flush()
            print(f"[INFO] Action trace CSV: {trace_path}", flush=True)

        while simulation_app.is_running():
            start_time = time.time()
            with torch.inference_mode():
                actions = policy(obs)
                if trace_writer is not None:
                    # Record the actor's output before scaling and clipping.
                    raw_action = actions[:, 0].clone()
                obs, _, dones, _ = env.step(actions)
                if trace_file is not None and trace_writer is not None:
                    target = asset.data.joint_effort_target[:, wheel_joint_id]
                    applied = asset.data.applied_torque[:, wheel_joint_id]
                    velocity = asset.data.joint_vel[:, wheel_joint_id]
                    position = asset.data.joint_pos[:, pendulum_joint_id]
                    # At a reset, the reported joint state already belongs to the next episode.
                    reset = dones.bool()
                    velocity = velocity.masked_fill(reset, float("nan"))
                    position = position.masked_fill(reset, float("nan"))
                    samples = torch.stack((raw_action, target, applied, velocity, position), dim=-1).cpu()
                    action_samples.append(samples[:, :3])
                    step = timestep + 1
                    timestamp_s = f"{step * dt:.9f}"
                    trace_writer.writerows(
                        (step, timestamp_s, env_id, *sample) for env_id, sample in enumerate(samples.tolist())
                    )
                    trace_file.flush()
                policy_nn.reset(dones)
            timestep += 1
            if (args_cli.video and timestep == args_cli.video_length) or (
                args_cli.action_stats and timestep == args_cli.action_stats_steps
            ):
                break

            # time delay for real-time evaluation
            sleep_time = dt - (time.time() - start_time)
            if args_cli.real_time and sleep_time > 0:
                time.sleep(sleep_time)

    # close the simulator
    env.close()
    if args_cli.action_stats:
        print_action_stats(action_samples)


if __name__ == "__main__":
    # run the main function
    main()
    # close sim app
    simulation_app.close()
