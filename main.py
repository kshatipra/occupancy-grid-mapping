"""Drives the simulated robot through the room and saves the map as a picture and a GIF."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter

from grid_map import GridMap
from simulator import MAX_RANGE, drive_path, scan


def main():
    random = np.random.default_rng(0)
    grid = GridMap(width=10, height=8)
    path = drive_path()

    figure, axis = plt.subplots(figsize=(6, 5))
    picture = axis.imshow(grid.probability(), cmap="gray_r", vmin=0, vmax=1, origin="lower",
                          extent=(-0.5, 10.5, -0.5, 8.5))
    trail, = axis.plot([], [], color="#1f77b4", linewidth=2)
    robot, = axis.plot([], [], "o", color="#d62728", markersize=9)
    axis.set_xlabel("x in m")
    axis.set_ylabel("y in m")
    axis.set_title("White: free, black: occupied, grey: unknown")
    figure.tight_layout()

    def step(number):
        x, y = path[number]
        grid.add_scan(x, y, *scan(x, y, random), MAX_RANGE)
        picture.set_data(grid.probability())
        trail.set_data(*zip(*path[:number + 1]))
        robot.set_data([x], [y])

    animation = FuncAnimation(figure, step, frames=len(path), init_func=lambda: None)
    animation.save("docs/mapping.gif", writer=PillowWriter(fps=12), dpi=80)

    probability = grid.probability()
    print(f"Used {len(path)} scans")
    print(f"Free cells: {(probability < 0.3).sum()}, occupied: {(probability > 0.7).sum()}, "
          f"unknown: {((probability >= 0.3) & (probability <= 0.7)).sum()}")
    print("Saved docs/mapping.gif")


if __name__ == "__main__":
    main()
