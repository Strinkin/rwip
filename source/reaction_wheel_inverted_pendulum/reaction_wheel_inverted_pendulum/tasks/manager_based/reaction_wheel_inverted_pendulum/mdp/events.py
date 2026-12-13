"""动量轮倒立摆任务的自定义事件函数。"""

from __future__ import annotations

from typing import TYPE_CHECKING

from isaaclab.utils.math import sample_uniform

if TYPE_CHECKING:
    import torch
    from isaaclab.envs import ManagerBasedRLEnv
    from isaaclab.managers import SceneEntityCfg


def push_by_setting_joint_velocity(
    env: ManagerBasedRLEnv,
    env_ids: torch.Tensor,
    velocity_delta_range: tuple[float, float],
    asset_cfg: SceneEntityCfg,
) -> None:
    """给选定关节的当前速度加上均匀采样的随机增量。"""
    asset = env.scene[asset_cfg.name]
    velocity = asset.data.joint_vel[env_ids][:, asset_cfg.joint_ids]
    delta = sample_uniform(*velocity_delta_range, velocity.shape, device=asset.device)
    asset.write_joint_velocity_to_sim(velocity + delta, joint_ids=asset_cfg.joint_ids, env_ids=env_ids)
