# Copyright (c) 2022-2026, The Isaac Lab Project Developers (https://github.com/isaac-sim/IsaacLab/blob/main/CONTRIBUTORS.md).
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import torch

from isaaclab.assets import Articulation
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils.math import wrap_to_pi

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedRLEnv


def joint_pos_target_l2(env: ManagerBasedRLEnv, target: float, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """计算关节角度偏离目标值的平方和。"""
    asset: Articulation = env.scene[asset_cfg.name]
    # 将关节角度折算到 ±π 范围内。
    joint_pos = wrap_to_pi(asset.data.joint_pos[:, asset_cfg.joint_ids])
    return torch.sum(torch.square(joint_pos - target), dim=1)


def pendulum_upright(env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """根据摆轴角度奖励直立姿态。"""
    asset: Articulation = env.scene[asset_cfg.name]
    angle = asset.data.joint_pos[:, asset_cfg.joint_ids].squeeze(-1)
    # 下垂时角度为 0、奖励为 -1；直立时角度为 ±π、奖励为 +1。
    return -torch.cos(angle)


def upright_hold(
    env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg, angle_scale: float, velocity_scale: float
) -> torch.Tensor:
    """奖励摆臂接近直立且角速度较低的状态。"""
    asset: Articulation = env.scene[asset_cfg.name]
    angle = asset.data.joint_pos[:, asset_cfg.joint_ids].squeeze(-1)
    angular_velocity = asset.data.joint_vel[:, asset_cfg.joint_ids].squeeze(-1)
    # 先求与直立角的差，再折算，保证从 ±π 两侧接近时得分一致。
    error = wrap_to_pi(angle - math.pi)
    return torch.exp(-0.5 * ((error / angle_scale).square() + (angular_velocity / velocity_scale).square()))
