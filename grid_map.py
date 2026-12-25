"""Builds a map from LiDAR scans. Every cell stores how sure we are that it is occupied."""

import math

import numpy as np

# What one beam tells us, as log-odds: positive means "occupied", negative means "free".
HIT = 0.9
MISS = -0.4
LIMIT = 5.0  # never become so sure that the map could not change any more


class GridMap:
    def __init__(self, width: float, height: float, cell_size: float = 0.1, margin: float = 0.5):
        self.cell_size = cell_size
        self.margin = margin
        rows = round((height + 2 * margin) / cell_size)
        columns = round((width + 2 * margin) / cell_size)
        self.log_odds = np.zeros((rows, columns))  # 0 means "no idea"

    def to_cell(self, x: float, y: float) -> tuple[int, int]:
        """Turns metres into (row, column)."""
        return (math.floor((y + self.margin) / self.cell_size),
                math.floor((x + self.margin) / self.cell_size))

    def add_scan(self, x: float, y: float, angles, distances, max_range: float) -> None:
        """Adds one scan that was taken at position (x, y)."""
        start = self.to_cell(x, y)
        for angle, distance in zip(angles, distances):
            end = self.to_cell(x + distance * math.cos(angle), y + distance * math.sin(angle))
            cells = line_cells(start, end)
            for cell in cells[:-1]:
                self._add(cell, MISS)  # the beam flew through here, so it is free
            if distance < max_range:
                self._add(cells[-1], HIT)  # the beam stopped here, so something is there

    def probability(self) -> np.ndarray:
        """Turns log-odds into probabilities from 0 (free) to 1 (occupied)."""
        return 1 / (1 + np.exp(-self.log_odds))

    def _add(self, cell: tuple[int, int], value: float) -> None:
        row, column = cell
        if 0 <= row < self.log_odds.shape[0] and 0 <= column < self.log_odds.shape[1]:
            self.log_odds[cell] = np.clip(self.log_odds[cell] + value, -LIMIT, LIMIT)


def line_cells(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    """Lists all cells on a straight line between two cells, both ends included."""
    steps = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
    if steps == 0:
        return [start]
    return [(round(start[0] + (end[0] - start[0]) * i / steps),
             round(start[1] + (end[1] - start[1]) * i / steps)) for i in range(steps + 1)]
