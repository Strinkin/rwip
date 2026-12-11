"""Actuator configuration for the reaction wheel."""

from isaaclab.actuators import ImplicitActuatorCfg

REACTION_WHEEL_ACTUATOR_CFG = ImplicitActuatorCfg(
    joint_names_expr=["joint2"],
    effort_limit_sim=1.0,
    velocity_limit_sim=1.0,
    stiffness=0.0,
    damping=0.0,
)
