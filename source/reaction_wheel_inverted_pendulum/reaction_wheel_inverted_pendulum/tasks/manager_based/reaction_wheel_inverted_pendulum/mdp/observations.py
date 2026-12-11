"""Observations for the reaction-wheel inverted pendulum."""

from __future__ import annotations

from typing import TYPE_CHECKING

from isaaclab.utils.math import quat_apply_inverse

if TYPE_CHECKING:
    import torch
    from isaaclab.envs import ManagerBasedRLEnv
    from isaaclab.managers import SceneEntityCfg


def pendulum_axis_angular_velocity(env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """Return the angular velocity about the pendulum link's local X axis in rad/s."""
    data = env.scene[asset_cfg.name].data
    quat_w = data.body_link_quat_w[:, asset_cfg.body_ids]  # 获取世界坐标系下的四元数
    ang_vel_w = data.body_link_ang_vel_w[:, asset_cfg.body_ids]  # 获取世界坐标系下的角速度
    ang_vel_b = quat_apply_inverse(quat_w, ang_vel_w)  # 将角速度从世界坐标系转换到局部坐标系
    return ang_vel_b[..., 0]  # 0表示局部坐标系下的X轴分量，即摆杆的轴向角速度
