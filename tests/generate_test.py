"""Maze generate testes"""
#pylint: disable = [E0401, W0212]
from collections import deque

import pytest

from modules.consts import LabCelTp


def _flat(maze: list[list]) -> list:
    """transform walls to flat list [[...], [...], ...] -> [...]"""
    flat = []
    for row in maze.walls:
        flat.extend(row)

    return flat


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_maze_dim(make_maze, height, width):
    """Demension of walls = (2H-1) x (2W-1)"""
    maze = make_maze(height, width)
    assert len(maze.walls) == 2 * height - 1
    assert all(len(row) == 2 * width - 1 for row in maze.walls)


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_enter_final(make_maze, height, width):
    """final and enter exists in maze"""
    flat = _flat(make_maze(height, width))
    assert LabCelTp.ENTER.value in flat
    assert LabCelTp.FINAL.value in flat


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_enter_isnt_final(make_maze, height, width):
    """compare final and enter"""
    maze = make_maze(height, width)
    assert maze.enter != maze.final


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_enter_final_on_borders(make_maze, height, width):
    """test location of final and enter"""
    maze = make_maze(height, width)
    for point in (maze.enter, maze.final):
        assert point.y in (0, maze.height - 1) or point.x in (0, maze.width - 1)


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_all_rooms_open(make_maze, height, width):
    """Checks whether all rooms are open"""
    maze = make_maze(height, width).walls
    for idr in range(height):
        for idc in range(width):
            assert maze[2 * idr][2 * idc] != LabCelTp.WALL.value


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_maze_is_tree(make_maze, height, width):
    """
    Сheck using BFS from the entrance all rooms must be reached
    """
    maze = make_maze(height, width)

    start = maze.enter
    visited = {start}
    queue = deque([start])

    while queue:
        point = queue.popleft()
        for neighbor in maze._possible_paths(point):
            other = neighbor[1] if neighbor[0] == point else neighbor[0]
            if other not in visited:
                wy = point.y + other.y
                wx = point.x + other.x

                if maze.walls[wy][wx] != LabCelTp.WALL.value:
                    visited.add(other)
                    queue.append(other)

    total = maze.height * maze.width
    assert len(visited) == total
