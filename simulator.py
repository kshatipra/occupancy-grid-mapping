"""A robot with a LiDAR in a room. This stands in for the real robot."""

import math

import numpy as np

# Walls and furniture as line segments (x1, y1, x2, y2) in metres.
ROOM = np.array([
    (0, 0, 10, 0), (10, 0, 10, 8), (10, 8, 0, 8), (0, 8, 0, 0),   # outer walls
    (4, 0, 4, 3), (4, 5, 4, 8),                                   # inner wall with a door
    (6.5, 5.2, 8.0, 5.2), (8.0, 5.2, 8.0, 6.2),                   # table
    (8.0, 6.2, 6.5, 6.2), (6.5, 6.2, 6.5, 5.2),
], dtype=float)

MAX_RANGE = 6.0


def scan(x: float, y: float, random: np.random.Generator, beams: int = 180):
    """Returns the angle and the measured distance of every beam."""
    angles = np.linspace(-math.pi, math.pi, beams, endpoint=False)
    dx, dy = np.cos(angles)[:, None], np.sin(angles)[:, None]
    x1, y1, x2, y2 = ROOM.T
    wall_x, wall_y = x2 - x1, y2 - y1

    # Where does "robot + t * beam" meet "wall start + u * wall"?
    denominator = dx * wall_y - dy * wall_x
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((x1 - x) * wall_y - (y1 - y) * wall_x) / denominator
        u = ((x1 - x) * dy - (y1 - y) * dx) / denominator
    t[~((t > 0) & (u >= 0) & (u <= 1))] = np.inf

    distances = t.min(axis=1) + random.normal(0, 0.02, beams)
    return angles, np.minimum(distances, MAX_RANGE)


def drive_path() -> list[tuple[float, float]]:
    """The robot drives from the left room through the door and around the table."""
    corners = [(1.5, 1.5), (2.0, 6.5), (2.5, 4.0), (5.2, 4.0), (5.2, 7.2), (9.0, 7.2), (9.0, 1.2), (5.5, 1.2)]
    path = []
    for (x1, y1), (x2, y2) in zip(corners, corners[1:]):
        steps = int(math.dist((x1, y1), (x2, y2)) / 0.25)
        path += [(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps)]
    return path
