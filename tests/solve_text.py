"""Maze solve testes"""
#pylint: disable = E0401
import pytest

from modules.consts import OFFSETS, LabCelTp


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_solve_return_path(make_maze, height, width):
    """test checks whether the algorithm finds a path"""
    maze = make_maze(height, width)
    assert maze.find_answer()


def _normalize_point(point: tuple[int]):
    """normalize point from walls cord to norm cord"""
    return [cord // 2 for cord in point]


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_solve_enter_final(make_maze, height, width):
    """test that enter in the start of solve and final in the end of solve"""
    maze = make_maze(height, width)
    answer = maze.find_answer()
    assert (
        maze.enter == _normalize_point(answer[0]) and
        maze.final == _normalize_point(answer[-1]))


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_solve_steps_neighbors(make_maze, height, width):
    """
    Сheck the sequence of paths for the proximity of neighboring
    points along the route"""
    answer = make_maze(height, width).find_answer()
    for current, nextt in zip(answer, answer[1:]):
        assert abs(current[0] - nextt[0]) + abs(current[1] - nextt[1]) == 1


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_path_not_throught_walls(make_maze, height, width):
    """
    Check the sequence hasn't walls in path
    """
    maze = make_maze(height, width)
    answer = maze.find_answer()
    for current, nextt in zip(answer, answer[1:]):
        idcy, idcx = _normalize_point(current)
        idny, idnx = _normalize_point(nextt)
        assert maze.walls[idcy + idny][idcx + idnx] != LabCelTp.WALL.value


def _find_answer_dfs(maze) -> list[tuple[int, int]]:
    """Find solve by DFS method"""
    walls_h = maze.height * 2 - 1
    walls_w = maze.width * 2 - 1
    start = (2 * maze.enter.y, 2 * maze.enter.x)
    finalt = (2 * maze.final.y, 2 * maze.final.x)

    prev = {start: None}
    stack = [start]

    while stack:
        row, column = stack.pop()

        if (row, column) == finalt:
            break

        for dr, dc in OFFSETS:
            new_row, new_column = row + dr, column + dc
            if not (0 <= new_row < walls_h and 0 <= new_column < walls_w):
                continue

            if maze.walls[new_row][new_column] == LabCelTp.WALL.value:
                continue

            if (new_row, new_column) in prev:
                continue

            prev[(new_row, new_column)] = (row, column)
            stack.append((new_row, new_column))

    if finalt not in prev:
        return []

    path = [finalt]

    while path[-1] != start:
        path.append(prev[path[-1]])

    return path[::-1]


@pytest.mark.parametrize("height,width", [(5, 5), (10, 10), (7, 10), (10, 7)])
def test_compare_dfs_bfs_results(make_maze, height, width):
    """compare two solves DFS and BFS"""
    maze = make_maze(height, width)
    assert maze.find_answer() == _find_answer_dfs(maze)
