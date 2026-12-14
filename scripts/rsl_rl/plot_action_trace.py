"""Show policy commands, motor torques, and wheel speed from a playback CSV."""

from __future__ import annotations

import argparse
import csv
import math
from bisect import bisect_left
from pathlib import Path

import matplotlib.pyplot as plt


SIGNALS = ("raw_action", "target_torque_nm", "applied_torque_nm", "wheel_velocity_rad_s")
POSITION_SIGNAL = "joint1_position_rad"


def enable_hover(ax, lines) -> None:
    """Show the nearest sampled point on any curve under the pointer."""
    figure = ax.get_figure()
    plot_axes = {line.axes for line, _ in lines}
    tooltip = ax.annotate(
        "",
        xy=(0, 0),
        xycoords="figure pixels",
        xytext=(12, 12),
        textcoords="offset points",
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.9},
        annotation_clip=False,
        zorder=20,
    )
    tooltip.set_in_layout(False)  # Keep hover text from resizing the subplots.
    tooltip.set_visible(False)

    def hide(_event):
        if tooltip.get_visible():
            tooltip.set_visible(False)
            figure.canvas.draw_idle()

    def move(event):
        if event.inaxes not in plot_axes or event.xdata is None:
            hide(event)
            return
        times = lines[0][0].get_xdata()
        if len(times) == 0:
            return

        index = bisect_left(times, event.xdata)
        neighbors = range(max(0, index - 1), min(len(times), index + 1))
        index = min(neighbors, key=lambda candidate: abs(times[candidate] - event.xdata))
        time_s = times[index]
        matches = []
        for line, unit in lines:
            value = line.get_ydata()[index]
            if not line.get_visible() or not math.isfinite(value):
                continue
            x, y = line.axes.transData.transform((time_s, value))
            distance = math.hypot(x - event.x, y - event.y)
            if distance <= 12:
                matches.append((distance, f"{line.get_label()}: {value:.5g} {unit}"))
        if not matches:
            hide(event)
            return

        tooltip.set_text("\n".join([f"Time: {time_s:.3f} s", *(label for _, label in sorted(matches))]))
        tooltip.xy = (event.x, event.y)
        right_half = event.x > figure.bbox.width / 2
        upper_half = event.y > figure.bbox.height / 2
        tooltip.set_position((-12 if right_half else 12, -12 if upper_half else 12))
        tooltip.set_horizontalalignment("right" if right_half else "left")
        tooltip.set_verticalalignment("top" if upper_half else "bottom")
        tooltip.set_visible(True)
        figure.canvas.draw_idle()

    figure.canvas.mpl_connect("motion_notify_event", move)
    figure.canvas.mpl_connect("figure_leave_event", hide)


def create_plots(env_id: int, signals: tuple[str, ...]):
    """Arrange plots of the available signals in one window."""
    lines = {signal: [] for signal in signals}
    styles = {
        "raw_action": ("Raw policy output", "tab:blue", "-", "(unitless)"),
        "target_torque_nm": ("Target torque", "tab:orange", "--", "N·m"),
        "applied_torque_nm": ("Applied torque", "tab:green", "-", "N·m"),
        "wheel_velocity_rad_s": ("Wheel velocity", "tab:purple", "-", "rad/s"),
        POSITION_SIGNAL: ("Pendulum angle", "tab:red", "-", "rad"),
    }
    units = {}

    def add_line(ax, signal):
        label, color, linestyle, unit = styles[signal]
        line, = ax.plot([], [], label=label, color=color, linestyle=linestyle)
        lines[signal].append(line)
        units[line] = unit
        return line

    figure = plt.figure(num=f"Action trace · env {env_id}", figsize=(12, 9), layout="constrained")
    grid = figure.add_gridspec(3, 2)
    first_ax = None
    velocity_cell = grid[2, 1] if POSITION_SIGNAL in lines else grid[2, :]
    for cell, title, ylabel, plot_signals in (
        (grid[0, :], "Policy output and torques", "Action (unitless)", ("raw_action",)),
        (grid[1, 0], "Raw policy output", "Action (unitless)", ("raw_action",)),
        (grid[1, 1], "Reaction-wheel torques", "Torque (N·m)", ("target_torque_nm", "applied_torque_nm")),
        (grid[2, 0], "Pendulum joint position", "Angle (rad)", (POSITION_SIGNAL,)),
        (velocity_cell, "Reaction-wheel velocity", "Velocity (rad/s)", ("wheel_velocity_rad_s",)),
    ):
        if any(signal not in lines for signal in plot_signals):
            continue
        ax = figure.add_subplot(cell, sharex=first_ax)
        if first_ax is None:
            first_ax = ax
        ax.set(title=title, xlabel="Simulation time (s)", ylabel=ylabel)
        ax.grid(alpha=0.25)
        handles = [add_line(ax, signal) for signal in plot_signals]
        hover_ax = ax
        if title == "Policy output and torques":
            torque_ax = ax.twinx()
            torque_ax.set_ylabel("Torque (N·m)")
            handles.extend(add_line(torque_ax, signal) for signal in ("target_torque_nm", "applied_torque_nm"))
            hover_ax = torque_ax
        enable_hover(hover_ax, [(line, units[line]) for line in handles])
        if plot_signals == (POSITION_SIGNAL,):
            handles.append(ax.axhline(0.0, color="gray", linestyle=":", label="Downward (0 rad)"))
            handles.append(ax.axhline(math.pi, color="gray", linestyle="--", label="Upright (±π rad)"))
            ax.axhline(-math.pi, color="gray", linestyle="--")
        ax.legend(handles=handles, loc="upper right")
    return figure, lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="CSV path printed by play.py --action_stats.")
    parser.add_argument("--env-id", type=int, default=0, help="Parallel environment to plot.")
    args = parser.parse_args()
    if args.env_id < 0:
        parser.error("--env-id must be non-negative.")

    with args.path.open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        columns = set(rows.fieldnames or ())
        missing = {"time_s", "env_id", *SIGNALS} - columns
        if missing:
            parser.error(f"CSV missing columns: {', '.join(sorted(missing))}")
        signals = (*SIGNALS, POSITION_SIGNAL) if POSITION_SIGNAL in columns else SIGNALS
        series = {key: [] for key in ("time_s", *signals)}
        for row in rows:
            if int(row["env_id"]) == args.env_id:
                for key, values in series.items():
                    values.append(float(row[key]))
    if not series["time_s"]:
        parser.error(f"No rows for env_id={args.env_id} in {args.path}.")

    figure, lines = create_plots(args.env_id, signals)
    for signal, signal_lines in lines.items():
        for line in signal_lines:
            line.set_data(series["time_s"], series[signal])
    for ax in figure.axes:
        ax.relim()
        ax.autoscale_view()
    plt.show()


if __name__ == "__main__":
    main()
