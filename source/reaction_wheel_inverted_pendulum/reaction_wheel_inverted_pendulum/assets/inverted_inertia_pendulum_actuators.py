"""Actuator configuration for the reaction wheel."""

from isaaclab.actuators import DCMotorCfg, ImplicitActuatorCfg

# 摆轴不接收控制指令，黏性摩擦暂用仿真估计值。
PASSIVE_PENDULUM_JOINT_CFG = ImplicitActuatorCfg(
    joint_names_expr=["joint1"],  # 匹配被动摆轴。
    velocity_limit_sim=100.0,  # PhysX 的摆轴速度保护上限，单位 rad/s。
    stiffness=0.0,  # PhysX 位置驱动增益，置零关闭位置纠偏。
    damping=0.0,  # PhysX 速度驱动增益，置零关闭速度纠偏。
    friction=0.0,  # 摆轴静摩擦，置零取消起动阻力。
    dynamic_friction=0.0,  # 摆轴动摩擦，置零取消转动时的库仑摩擦。
    viscous_friction=0.001,  # 摆轴黏性摩擦系数，阻力矩随转速增大。
)

# GM4108H-120T 按 iFlight 的 20 V 规格建模，堵转力矩暂用估计值。
REACTION_WHEEL_ACTUATOR_CFG = DCMotorCfg(
    joint_names_expr=["joint2"],  # 匹配飞轮电机轴。
    effort_limit=0.15,  # 电机输出力矩上限，取厂家负载力矩范围的近似中值，单位 N·m。
    effort_limit_sim=0.15,  # PhysX 的关节力矩上限，单位 N·m。
    saturation_effort=0.18,  # 暂估堵转力矩，用于计算力矩–转速曲线，单位 N·m。
    velocity_limit=59.4,  # 电机模型的空载转速，取厂家 20 V 空载上端 567 rpm。
    velocity_limit_sim=59.4,  # PhysX 飞轮相对转速硬上限，取厂家空载上端 567 rpm。
    stiffness=0.0,  # 电机模型的位置增益，置零关闭位置纠偏。
    damping=0.0,  # 电机模型的速度增益，置零关闭速度纠偏。
)
