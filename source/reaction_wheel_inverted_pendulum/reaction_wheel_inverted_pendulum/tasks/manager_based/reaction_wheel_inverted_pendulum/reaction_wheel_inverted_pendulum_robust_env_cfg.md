# 动量轮倒立摆的普通配置与鲁棒配置

普通任务在标称模型上学习从下垂摆起。鲁棒任务在不同质量、惯量、重心和摆轴摩擦条件下训练，并在回合中给摆臂加随机扰动。鲁棒训练把初始摆角扩展到一整圈，让策略也能练习从中途角度和直立附近开始控制。鲁棒回放会把摆臂放回下垂附近，用于观察实际摆起过程。

## 配置对照

| 项目 | 普通任务 | 鲁棒训练 | 鲁棒回放 |
| --- | --- | --- | --- |
| 任务 ID | `Reaction-Wheel-Inverted-Pendulum-v0` | `Reaction-Wheel-Inverted-Pendulum-Robust-v0` | `Reaction-Wheel-Inverted-Pendulum-Robust-Play-v0` |
| 默认并行环境数 | 4096 | 4096 | 4096，可用 `--num_envs 1` 单独观察 |
| 摆臂 `joint1` 初始角 | 下垂附近，`[-0.1, 0.1] rad` | 一整圈，`[-3.14159, 3.14159] rad` | 下垂附近，`[-0.1, 0.1] rad` |
| 域随机和回合内扰动 | 关闭 | 四项开启 | 四项开启 |
| 观测 | `policy` 和 `critic` 两组，各 5 维，内容相同 | 继承普通任务的两组观测 | 继承普通任务的两组观测 |
| Actor / Critic 观测归一化 | 均关闭 | 均开启 | 加载训练权重中的归一化统计量 |
| 每环境每轮采样 | 16 步，模拟时间 0.16 s | 32 步，模拟时间 0.32 s | 仅推理 |
| `max_iterations` | 1000 | 1000 | 仅推理 |
| 默认日志目录 | `logs/rsl_rl/reaction_wheel_inverted_pendulum/` | `logs/rsl_rl/reaction_wheel_inverted_pendulum_robust/` | 从鲁棒训练目录选取权重 |

初始角以自然下垂为零点，直立对应约 `±π rad`。三个入口都从零摆轴角速度起步，飞轮也都以零角度、零转速重置。

## 四项随机化与扰动

| 代码中的事件 | 何时生效 | 实际改变的量 |
| --- | --- | --- |
| `randomize_link_mass` | 每次回合重置 | 分别对摆臂 `link1` 和飞轮 `link2` 采样质量倍率，范围是标称质量的 90% 至 110%。每个连杆的惯量随其质量同比缩放。 |
| `randomize_pendulum_friction` | 每次回合重置 | 对摆轴 `joint1` 的摩擦系数按标称值乘以 `0.7–1.3`。当前标称为零的静摩擦和动摩擦仍为零，实际变化的是黏性摩擦。 |
| `randomize_pendulum_com` | 每个并行环境启动时采样一次 | 沿摆臂 `link1` 的局部 Z 轴给重心加 `[-2, 2] mm` 偏移。随后该环境的各回合使用同一偏移，避免偏移随重置累积。 |
| `perturb_pendulum` | 回合运行中，各环境独立计时，间隔 `1.5–3.0 s` | 给摆轴 `joint1` 的当前角速度加上 `[-0.5, 0.5] rad/s` 的随机增量，模拟短时轻推。 |

质量、摩擦、重心偏移和速度增量均在各自范围内均匀采样。不同并行环境可以有不同的物理参数和扰动时间。普通任务也会在下垂附近随机采样起始角，但物理参数使用标称值。

`perturb_pendulum` 在鲁棒环境配置中指定触发时间、目标关节和增量范围。具体的速度读写由 [`mdp/events.py`](mdp/events.py) 中的 `push_by_setting_joint_velocity()` 实现。它读取关节当前速度，加上采样值，再调用 Isaac Lab 的 `write_joint_velocity_to_sim()` 写回。

## Actor 和 Critic 怎么读取观测

普通环境的 `ObservationsCfg` 用两个独立的 `PolicyCfg()` 实例创建 `policy` 和 `critic`。两个组的输入内容相同，所以共用配置类。鲁棒训练和回放直接继承这两个组。

每组都是 5 维，依次为摆臂局部坐标系下的三轴重力投影、摆轴角速度、飞轮角速度。当前 PPO 配置省略了 `obs_groups`，本机 RSL-RL 3.1.2 会按组名自动匹配：Actor 取 `policy`，Critic 取 `critic`。该版本会提示自动匹配未来可能移除。

普通任务将观测直接送入网络。鲁棒任务在 Actor 和 Critic 的网络输入端各自逐维做标准化。训练时累计每一维的均值和标准差，回放时使用 checkpoint 中保存的统计量。

## 两套配置共用的部分

- **资产、动作和时序。** 共用倒立摆模型、固定底座和执行器。策略只对飞轮 `joint2` 发出一个连续动作，按 `0.15 N·m` 缩放后裁剪到 `[-0.15, 0.15] N·m`。摆轴 `joint1` 从动。物理和执行器以 500 Hz 更新，策略以 100 Hz 更新。回合 8 秒，仅按超时结束。
- **奖励。** `upright` 用 `-cos(摆角)` 鼓励摆起，`upright_hold` 奖励接近直立且摆轴角速度较小的状态。两项权重均为 `1.0`，保持奖励的角度尺度为 `0.20 rad`、速度尺度为 `0.50 rad/s`。
- **PPO 网络和优化。** Actor 和 Critic 都是两层 `[32, 32]`、ELU 激活。初始动作噪声标准差为 `1.0`，学习率为 `0.001` 且使用自适应调度，`gamma = 0.99`、`lam = 0.95`。每批训练 5 个 epoch，拆成 4 个小批，默认种子为 42，每 50 次更新保存一次权重。

鲁棒训练的默认预算是 `4096 × 32 × 1000 = 131,072,000` 次环境交互。复现此前验证通过的 256 环境、1000 次更新配置时，训练命令需加 `--num_envs 256`，这时预算为 `256 × 32 × 1000 = 8,192,000` 次环境交互。

此前用种子 42 做过约 819 万次交互的对照。`256 × 999` 和 `128 × 1999` 都训练出了可平衡的策略，普通评估分别通过 192/192 和 191/192，重载评估均为 48/48。

## 训练和回放

从仓库根目录运行。

```bash
# 普通任务
python scripts/rsl_rl/train.py --task Reaction-Wheel-Inverted-Pendulum-v0 --headless
python scripts/rsl_rl/play.py --task Reaction-Wheel-Inverted-Pendulum-v0 --num_envs 1

# 鲁棒任务
python scripts/rsl_rl/train.py --task Reaction-Wheel-Inverted-Pendulum-Robust-v0 --headless
python scripts/rsl_rl/play.py --task Reaction-Wheel-Inverted-Pendulum-Robust-Play-v0 --num_envs 1
```

`--num_envs` 和训练命令中的 `--max_iterations` 会覆盖配置默认值。回放时可用 `--checkpoint <路径>` 指定权重。

环境与奖励见 [普通环境配置](reaction_wheel_inverted_pendulum_env_cfg.py) 和 [鲁棒环境配置](reaction_wheel_inverted_pendulum_robust_env_cfg.py)，PPO 参数见 [PPO 配置](agents/rsl_rl_ppo_cfg.py)，任务 ID 见 [任务注册](__init__.py)。
