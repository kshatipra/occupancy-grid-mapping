import numpy as np
import pytest

from grid_map import LIMIT, GridMap, line_cells
from simulator import MAX_RANGE, scan


def test_line_contains_both_ends():
    assert line_cells((0, 0), (0, 3)) == [(0, 0), (0, 1), (0, 2), (0, 3)]
    assert line_cells((2, 2), (2, 2)) == [(2, 2)]


def test_a_new_map_knows_nothing():
    assert np.all(GridMap(2, 2).probability() == 0.5)


def test_beam_marks_free_cells_and_the_hit():
    grid = GridMap(3, 1)
    grid.add_scan(0.55, 0.55, [0.0], [1.0], max_range=5.0)
    probability = grid.probability()
    assert probability[grid.to_cell(1.55, 0.55)] > 0.5
    assert probability[grid.to_cell(1.05, 0.55)] < 0.5


def test_beam_that_hits_nothing_marks_no_obstacle():
    grid = GridMap(3, 1)
    grid.add_scan(0.55, 0.55, [0.0], [1.0], max_range=1.0)
    assert grid.probability().max() == 0.5


def test_repeated_scans_make_the_map_more_certain_up_to_a_limit():
    grid = GridMap(3, 1)
    cell = grid.to_cell(1.55, 0.55)
    grid.add_scan(0.55, 0.55, [0.0], [1.0], max_range=5.0)
    once = grid.probability()[cell]
    for _ in range(50):
        grid.add_scan(0.55, 0.55, [0.0], [1.0], max_range=5.0)
    assert grid.probability()[cell] > once
    assert grid.log_odds.max() == LIMIT


def test_simulated_lidar_measures_the_distance_to_the_wall():
    angles, distances = scan(2.0, 4.0, np.random.default_rng(0))
    to_the_left_wall = distances[np.argmin(np.abs(angles + np.pi))]
    assert to_the_left_wall == pytest.approx(2.0, abs=0.1)
    assert distances.max() <= MAX_RANGE
