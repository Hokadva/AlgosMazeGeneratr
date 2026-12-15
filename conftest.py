"""Conftest file"""
import pytest
from modules.maze import Maze


@pytest.fixture
def make_maze():
    """Maze fabric make_maze(height, width)"""
    def _make(height, width):
        maze = Maze(height, width)
        maze.regenerate_maze()
        return maze
    return _make
