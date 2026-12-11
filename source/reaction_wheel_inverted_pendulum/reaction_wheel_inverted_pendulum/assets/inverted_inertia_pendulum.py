"""Isaac Lab asset configuration for the reaction-wheel inverted pendulum."""

from pathlib import Path

from isaaclab.assets import ArticulationCfg
from isaaclab.sim import UrdfConverterCfg, UrdfFileCfg

# from isaaclab.sim import UsdFileCfg

from .inverted_inertia_pendulum_actuators import PASSIVE_PENDULUM_JOINT_CFG, REACTION_WHEEL_ACTUATOR_CFG

_WORKSPACE_ROOT = Path(__file__).resolve().parents[4]
_URDF_PATH = (
    _WORKSPACE_ROOT
    / "sw2urdf_export2/ROS2/inverted_inertia_pendulum/urdf"
    / "inverted_inertia_pendulum.urdf"
)

# _USD_PATH = (
#     _WORKSPACE_ROOT
#     / "sw2urdf_export2/ROS2/inverted_inertia_pendulum/urdf"
#     / "inverted_inertia_pendulum/inverted_inertia_pendulum.usd"
# )

INVERTED_INERTIA_PENDULUM_CFG = ArticulationCfg(
    # spawn=UsdFileCfg(usd_path=str(_USD_PATH)),
    spawn=UrdfFileCfg(
        asset_path=str(_URDF_PATH),
        fix_base=True,
        joint_drive=UrdfConverterCfg.JointDriveCfg(
            target_type="none",
            gains=UrdfConverterCfg.JointDriveCfg.PDGainsCfg(stiffness=0.0, damping=0.0),
        ),
    ),
    # 抬高固定底座，为自然下垂时的飞轮留出离地间隙。
    init_state=ArticulationCfg.InitialStateCfg(pos=(0.0, 0.0, 0.20)),
    actuators={
        "passive_pendulum": PASSIVE_PENDULUM_JOINT_CFG,
        "reaction_wheel": REACTION_WHEEL_ACTUATOR_CFG,
    },
)
