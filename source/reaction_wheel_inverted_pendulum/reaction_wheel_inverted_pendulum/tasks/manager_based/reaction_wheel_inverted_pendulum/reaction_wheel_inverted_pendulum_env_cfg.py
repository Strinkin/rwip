# Copyright (c) 2022-2025, The Isaac Lab Project Developers (https://github.com/isaac-sim/IsaacLab/blob/main/CONTRIBUTORS.md).
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

from dataclasses import replace

import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.envs import ManagerBasedRLEnvCfg
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass

from .mdp import isaac_mdp, local_obs, local_rewards

##
# Pre-defined configs
##

from reaction_wheel_inverted_pendulum.assets.inverted_inertia_pendulum import INVERTED_INERTIA_PENDULUM_CFG  # isort:skip


##
# Scene definition
##


@configclass
class ReactionWheelInvertedPendulumSceneCfg(InteractiveSceneCfg):
    """动量轮倒立摆场景配置。"""

    # ground plane
    ground = AssetBaseCfg(
        prim_path="/World/ground",
        spawn=sim_utils.GroundPlaneCfg(size=(100.0, 100.0)),
    )

    reaction_wheel_inverted_pendulum: ArticulationCfg = replace(
        INVERTED_INERTIA_PENDULUM_CFG,
        prim_path="{ENV_REGEX_NS}/Robot"
    )


    # lights
    dome_light = AssetBaseCfg(
        prim_path="/World/DomeLight",
        spawn=sim_utils.DomeLightCfg(color=(0.9, 0.9, 0.9), intensity=500.0),
    )


##
# MDP settings
##


@configclass
class ActionsCfg:
    """Action specifications for the MDP."""

    joint_effort = isaac_mdp.JointEffortActionCfg(
        asset_name="reaction_wheel_inverted_pendulum",
        joint_names=["joint2"],
        scale=0.15,  # 将 Actor 的无量纲原始输出乘以 0.15，得到目标力矩（N·m）。
        clip={"joint2": (-0.15, 0.15)},  # 将缩放后的目标力矩裁剪到 [-0.15, 0.15] N·m。
    )


@configclass
class ObservationsCfg:
    """Observation specifications for the MDP."""

    @configclass
    class PolicyCfg(ObsGroup):
        """Observations for policy group."""

        # observation terms (order preserved)
        pendulum_gravity = ObsTerm(
            func=isaac_mdp.body_projected_gravity_b,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1"])},
        )
        pendulum_angular_velocity = ObsTerm(
            func=local_obs.pendulum_axis_angular_velocity,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1"])},
        )
        wheel_angular_velocity = ObsTerm(
            func=isaac_mdp.joint_vel,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint2"])},
        )

        def __post_init__(self) -> None:
            self.enable_corruption = False
            self.concatenate_terms = True

    # 创建 policy 观测组供 Actor 使用。在这里等价于 policy = PolicyCfg()。
    policy: PolicyCfg = PolicyCfg()

    """
    Critic 和 Actor 读取相同的 5 维观测，因此复用 PolicyCfg 创建 critic 组。
    如果单独定义 CriticCfg，下面的写法等价。

    @configclass
    class CriticCfg(ObsGroup):
        pendulum_gravity = ObsTerm(
            func=isaac_mdp.body_projected_gravity_b,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1"])},
        )
        pendulum_angular_velocity = ObsTerm(
            func=local_obs.pendulum_axis_angular_velocity,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1"])},
        )
        wheel_angular_velocity = ObsTerm(
            func=isaac_mdp.joint_vel,
            params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint2"])},
        )

        def __post_init__(self) -> None:
            self.enable_corruption = False
            self.concatenate_terms = True

    critic: CriticCfg = CriticCfg()
    """
    critic: PolicyCfg = PolicyCfg()


@configclass
class EventCfg:
    """Configuration for events."""

    # 摆臂从自然下垂附近静止释放。
    reset_pendulum = EventTerm(
        func=isaac_mdp.reset_joints_by_offset,
        mode="reset",
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint1"]),
            "position_range": (-0.1, 0.1),
            "velocity_range": (0.0, 0.0),
        },
    )

    # 飞轮每回合从零角度、零转速启动。
    reset_wheel = EventTerm(
        func=isaac_mdp.reset_joints_by_offset,
        mode="reset",
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint2"]),
            "position_range": (0.0, 0.0),
            "velocity_range": (0.0, 0.0),
        },
    )


@configclass
class RewardsCfg:
    """Reward terms for the MDP."""

    # (1) 存活奖励
    # alive = RewTerm(func=isaac_mdp.is_alive, weight=1.0)
    # (2) 非超时终止时扣分（当前只有超时，故不触发）
    # terminating = RewTerm(func=isaac_mdp.is_terminated, weight=-2.0)
    # (3) 摆起引导：摆臂越接近直立，得分越高。
    upright = RewTerm(
        func=local_rewards.pendulum_upright,
        weight=1.0,
        params={"asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint1"])},
    )
    # (4) 低速直立奖励：角度误差和摆轴角速度越小，得分越高。
    upright_hold = RewTerm(
        func=local_rewards.upright_hold,
        weight=1.0,
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint1"]),
            "angle_scale": 0.20,  # 直立角度误差的平滑尺度，单位 rad。
            "velocity_scale": 0.50,  # 摆轴角速度的平滑尺度，单位 rad/s。
        },
    )


@configclass
class TerminationsCfg:
    """Termination terms for the MDP."""

    # 摆起期间只按回合时限结束。
    time_out = DoneTerm(func=isaac_mdp.time_out, time_out=True)


##
# Environment configuration
##


@configclass
class ReactionWheelInvertedPendulumEnvCfg(ManagerBasedRLEnvCfg):
    # num_envs 是并行环境数量，env_spacing 是网格中相邻环境坐标原点的间距，单位为米。
    scene: ReactionWheelInvertedPendulumSceneCfg = ReactionWheelInvertedPendulumSceneCfg(num_envs=4096, env_spacing=4.0)
    # Basic settings
    observations: ObservationsCfg = ObservationsCfg()
    actions: ActionsCfg = ActionsCfg()
    events: EventCfg = EventCfg()
    # MDP settings
    rewards: RewardsCfg = RewardsCfg()
    terminations: TerminationsCfg = TerminationsCfg()

    # Post initialization
    def __post_init__(self) -> None:
        """Post initialization."""
        # general settings
        self.decimation = 5  # 每 5 个物理步更新一次策略动作，频率为 100 Hz。
        self.episode_length_s = 8
        # viewer settings
        self.viewer.eye = (8.0, 0.0, 5.0)
        # simulation settings
        self.sim.dt = 1 / 500  # 物理仿真与执行器每 2 ms 更新一次，频率为 500 Hz。
        self.sim.render_interval = self.decimation
