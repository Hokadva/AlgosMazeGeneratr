"""
File that contains:
Point - point of room in maze
Path - path between two neighboring cells
Maze - maze class can generate, scan, solve maze
"""
#pylint: disable = [W0201. W0612, E0602, W0401, C0115, E0401]
import heapq
from collections import deque
from random import choice, randint

from modules.consts import *


class MazeException(Exception):
    """Exception for skip pep8 errors"""
    def __init__(self, *args):
        super().__init__(*args)


class Point:
    """Point of room in maze"""
    def __init__(self, cords: tuple[int]):
        """class initialization"""
        self.x = cords[1]
        self.y = cords[0]

    def _string_point(self) -> str:
        """return string representation"""
        return f"({self.y}, {self.x})"

    def __str__(self):
        """str magic method"""
        return self._string_point()

    def __repr__(self):
        """repr megic method"""
        return self._string_point()

    def __iter__(self):
        """iter magic method"""
        return iter((self.y, self.x))

    def __getitem__(self, index: int):
        """
        getitem magic method
        return y if index % 2 = 0
        return x if index % 2 = 1
        """
        return self.x if index % 2 else self.y

    def __lt__(self, other):
        """lt magic method"""
        if not isinstance(other, Point):
            return NotImplemented

        return (self.y, self.x) < (other.y, other.x)

    def __eq__(self, other):
        """
        eq magic method, allows to make a compare with Point
        and Point/tuple/list type
        """
        return (
            isinstance(other, (Point, tuple, list)) and
            (self[0], self[1]) == (other[0], other[1]))

    def __hash__(self):
        """hash magic method"""
        return hash((self.y, self.x))


class Path:
    """path between two neighboring cells"""
    def __init__(self, point_1: Point, point_2: Point, weight: int = None):
        """class initialization"""
        self.point_1 = point_1
        self.point_2 = point_2
        self.weight = weight

    def _string_path(self) -> str:
        """return string representation of class"""
        return f"{self.point_1} <-> {self.point_2}"

    def _set_weight(self, weight: int):
        """setter for weight"""
        self.weight = weight
        return self

    def __iter__(self):
        """iter magic method"""
        return iter((self.point_1, self.point_2))

    def __getitem__(self, index: int):
        """getitem magic method"""
        return self.point_2 if index % 2 else self.point_1

    def __str__(self):
        """str magic method"""
        return self._string_path()

    def __repr__(self):
        """repr magic method"""
        return self._string_path()


class Maze:
    """maze class can generate, scan, solve maze"""
    def __init__(self, height: int = 5, width: int = 5):
        """class initialization"""
        if not isinstance(height, int) or not isinstance(width, int):
            raise TypeError("height and width must be int")

        if height < 1 or width < 1:
            raise ValueError("height and width must be >= 1")

        self.width = width
        self.height = height

    def _random_point(self) -> Point:
        """return random point in border of maze"""
        if self.height == 1 or self.width == 1:
            raise ValueError("The 1x1 maze has no boundary for entry/final")

        return Point(choice((
            (0, randint(1, self.width - 1)),
            (self.height - 1, randint(1, self.width - 1)),
            (randint(1, self.height - 1), 0),
            (randint(1, self.height - 1), self.width - 1))
        ))

    def _create_enter_final_mtrx(self):
        """create enter, final func and walls"""
        self.enter = self._random_point()
        self.final = self._random_point()

        while self.final == self.enter:
            self.final = self._random_point()

        self.walls = [
            [LabCelTp.WALL.value for _ in range(2 * self.width - 1)]
            for _ in range(2 * self.height - 1)
        ]
        self._open_room(self.enter)
        self._open_room(self.final)

    def regenerate_maze(self):
        """generate maze by Prim algorythm"""
        self._create_enter_final_mtrx()

        visited = {self.enter}
        heap = []
        paths = []

        def push_edges(point):
            """push path to heapq"""
            for pt, neighbor in self._possible_paths(point):
                if neighbor not in visited:
                    w = randint(MIN_WEIGHT, MAX_WEIGHT)
                    heapq.heappush(heap, (w, pt, neighbor))

        push_edges(self.enter)

        while heap:
            w, first, second = heapq.heappop(heap)
            if second in visited:
                continue

            paths.append(Path(first, second))
            visited.add(second)
            self._carve(first, second)
            push_edges(second)

        self._set_enter_final()

    def find_answer(self) -> list:
        """solve maze by BFS algorythm"""
        walls_h = len(self.walls)
        walls_w = len(self.walls[0])
        start = (2 * self.enter.y, 2 * self.enter.x)
        final = (2 * self.final.y,  2 * self.final.x)
        prev = {start: None}
        queue = deque([start])

        while queue:
            row, column = queue.popleft()

            if (row, column) == final:
                break

            for dr, dc in OFFSETS:
                new_row, new_column = row + dr, column + dc
                if not (0 <= new_row < walls_h and 0 <= new_column < walls_w):
                    continue

                if self.walls[new_row][new_column] == LabCelTp.WALL.value:
                    continue

                if (new_row, new_column) in prev:
                    continue

                prev[(new_row, new_column)] = (row, column)
                queue.append((new_row, new_column))

        if final not in prev:
            return []

        path = [final]
        while path[-1] != start:
            path.append(prev[path[-1]])
        return path[::-1]

    def _set_enter_final(self):
        """set enter and final in walls (maze)"""
        self.walls[2 * self.enter.y][2 * self.enter.x] = LabCelTp.ENTER.value
        self.walls[2 * self.final.y][2 * self.final.x] = LabCelTp.FINAL.value

    def scan_validate_maze_s(self, maze: str):
        """
        scan and validate maze from str representation, like
        # E #
        #   #
        # S $
        """
        if not isinstance(maze, str):
            raise TypeError("maze must be str")

        if not maze.strip():
            raise ValueError("Empty maze")

        start_cord = None
        final_cord = None
        walls = []

        rows = maze.split("\n")
        if len({len(row) for row in rows}) > 1:
            raise ValueError("Rows of maze must be same length")

        for idr, row in enumerate(rows):
            walls.append([])
            for idx, el in enumerate(row):
                if el not in labirynt_symbols.values():
                    raise ValueError(f"Bad symbol - {el}")

                walls[idr].append(symbol_to_lab.get(el))

                if el == labirynt_symbols[LabCelTp.ENTER.value]:
                    start_cord = (idr, idx)
                    continue

                if el == labirynt_symbols[LabCelTp.FINAL.value]:
                    final_cord = (idr, idx)

        if not (start_cord and final_cord):
            raise ValueError("can't found start or final")

        self.walls = walls
        self.height = (len(walls) + 1) // 2
        self.width = (len(walls[0]) + 1) // 2

        if self._validate_start_final_cords(start_cord, final_cord):
            raise ValueError("bad start or final cord")

        self.enter = self._transformate_cord_to_point(start_cord)
        self.final = self._transformate_cord_to_point(final_cord)

        return bool(self.find_answer())

    @staticmethod
    def _transformate_cord_to_point(cord: tuple) -> Point:
        """transform norm cord to cord in walls"""
        return Point((int(cord[0] / 2), int(cord[1] / 2)))

    @staticmethod
    def _validate_start_final_cords(start: tuple, final: tuple) -> bool:
        """validate start and final cords"""
        return any(cord / 2 != int(cord / 2) for points in (start, final)
                   for cord in points)

    def scan_validate_maze_w(self, maze: list[list]):
        """
        scan and validate maze from str representation, like
        [0, 0, 3]
        [0, 1, 1]
        [0, 0, 2]
        """
        if not isinstance(maze, list) or not maze:
            raise TypeError("maze must be non-empty list")

        if not all(isinstance(row, list) for row in maze):
            raise TypeError("each row of maze must be a list")

        if len({len(row) for row in maze}) > 1:
            raise ValueError("Rows of maze must be same length")

        start_cord = None
        final_cord = None
        self.height = (len(maze) + 1) // 2
        self.width = (len(maze[0]) + 1) // 2

        for idr, row in enumerate(maze):
            for idx, el in enumerate(row):
                if el not in labirynt_symbols.keys():
                    raise ValueError("bad symbol")

                if el == LabCelTp.ENTER.value:
                    start_cord = (idr, idx)

                if el == LabCelTp.FINAL.value:
                    final_cord = (idr, idx)

        if not (start_cord and final_cord):
            raise ValueError("can't found start or final")

        if self._validate_start_final_cords(start_cord, final_cord):
            raise ValueError("bad start or final cord")

        self.walls = maze
        self.enter = self._transformate_cord_to_point(start_cord)
        self.final = self._transformate_cord_to_point(final_cord)

        return bool(self.find_answer())

    def _carve(self, a: Point, b: Point):
        """create path between two rooms in maze"""
        self._open_room(a)
        self._open_room(b)
        wy = a.y + b.y
        wx = a.x + b.x
        self.walls[wy][wx] = LabCelTp.OPEN_ROOM.value

    def _possible_paths(self, point: Point) -> list[Path]:
        """find all of possible path of selected point"""
        paths = []
        for offsets in OFFSETS:
            new_point = Point(
                tuple(point[idx] + el for idx, el in enumerate(offsets)))
            if (new_point[0] + 1 > self.height or new_point[0] < 0 or
                new_point[1] + 1 > self.width or new_point[1] < 0):
                continue

            paths.append(Path(point, new_point))

        return paths

    def _open_room(self, p: Point):
        """set open room value in maze"""
        self.walls[2 * p.y][2 * p.x] = LabCelTp.OPEN_ROOM.value

    def __str__(self):
        """str magic method"""
        lines = []
        for r, row in enumerate(self.walls):
            line = "".join(labirynt_symbols[cell] for cell in row)
            lines.append(line)

        return "\n".join(lines)
