训练鲁棒倒立摆策略，回放最新权重一回合并保存动作、力矩、飞轮转速和摆臂角度的 CSV，最后弹窗显示时序曲线。

```bash
cd ~/rl_lab/reaction_wheel_inverted_pendulum
```

## 训练

```bash
python scripts/rsl_rl/train.py   --task Reaction-Wheel-Inverted-Pendulum-Robust-v0   --num_envs 256 --max_iterations 2000 --headless
```

## 回放并保存 CSV

```bash
python scripts/rsl_rl/play.py   --task Reaction-Wheel-Inverted-Pendulum-Robust-Play-v0   --num_envs 1 --headless --action_stats --action_stats_steps 800  --real-time
```

## 绘图

```bash
python scripts/rsl_rl/plot_action_trace.py "<checkpoint目录>/action_trace.csv"
```
