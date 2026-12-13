"""动量轮倒立摆的鲁棒训练配置。"""

from __future__ import annotations

from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

from .mdp import isaac_mdp, local_events
from .reaction_wheel_inverted_pendulum_env_cfg import EventCfg, ReactionWheelInvertedPendulumEnvCfg


@configclass
class RobustEventCfg(EventCfg):
    """继承基准重置逻辑，并加入域随机化和运行时扰动。"""

    # 每次重置时按标称值随机化，两条连杆的惯量随各自质量同比缩放。
    randomize_link_mass = EventTerm(
        func=isaac_mdp.randomize_rigid_body_mass,  # pyright: ignore[reportArgumentType]
        mode="reset",
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1", "link2"]),
            "mass_distribution_params": (0.9, 1.1),
            "operation": "scale",
            "recompute_inertia": True,
        },
    )

    # 每次重置时缩放摆轴摩擦，标称为零的静摩擦和动摩擦仍为零。
    randomize_pendulum_friction = EventTerm(
        func=isaac_mdp.randomize_joint_parameters,  # pyright: ignore[reportArgumentType]
        mode="reset",
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint1"]),
            "friction_distribution_params": (0.7, 1.3),
            "operation": "scale",
        },
    )

    # 启动时给每个环境采样一次，避免内置的加法偏移在多次重置后累积。重心沿 z 轴偏移量在 [-2mm, 2mm] 范围内。
    randomize_pendulum_com = EventTerm(
        func=isaac_mdp.randomize_rigid_body_com,
        mode="startup",
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", body_names=["link1"]),
            "com_range": {"z": (-0.002, 0.002)},
        },
    )

    # 各环境独立计时，仅改变 joint1 的角速度。
    perturb_pendulum = EventTerm(
        func=local_events.push_by_setting_joint_velocity,
        mode="interval",
        interval_range_s=(1.5, 3.0),  # 每隔 1.5~3.0 秒随机扰动一次
        params={
            "asset_cfg": SceneEntityCfg("reaction_wheel_inverted_pendulum", joint_names=["joint1"]),
            "velocity_delta_range": (-0.5, 0.5),
        },
    )


@configclass
class ReactionWheelInvertedPendulumRobustPlayEnvCfg(ReactionWheelInvertedPendulumEnvCfg):
    """保留域随机与扰动，从自然下垂附近回放。"""

    events: RobustEventCfg = RobustEventCfg()


@configclass
class ReactionWheelInvertedPendulumRobustEnvCfg(ReactionWheelInvertedPendulumRobustPlayEnvCfg):
    """从一整圈的不同摆臂角度开始训练。"""

    def __post_init__(self) -> None:
        super().__post_init__()
        self.events.reset_pendulum.params["position_range"] = (-3.14159, 3.14159)
