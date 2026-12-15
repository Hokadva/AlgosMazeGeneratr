"""File that contains funcs that create, scan images with mazes"""
#pylint: disable = [E0602, W0401, E0401, W0640, R0914]
from math import gcd, isqrt
from typing import Optional

from PIL import Image

from modules.consts import *
from modules.consts import LabCelTp


def save_maze_image(
        walls: list[list], filename: str,
        cell_size: int = 20, path: Optional[str] = None):
    """Save the maze as PNG/JPEG."""
    if not walls or not walls[0]:
        raise ValueError("Empty maze")

    if cell_size < 1:
        raise ValueError("cell_size must be >= 1")

    if not isinstance(filename, str):
        raise TypeError("filename must be str")

    height, width = len(walls), len(walls[0])
    img = Image.new("RGB", (width * cell_size, height * cell_size), (255, 255, 255))
    pixels = img.load()

    for row in range(height):
        for column in range(width):
            color = COLORS.get(walls[row][column], (255, 255, 255))
            for dr in range(cell_size):
                for dc in range(cell_size):
                    pixels[column * cell_size + dc, row * cell_size + dr] = color

    if path:
        for row, column in path[1:-1]:
            for dr in range(cell_size):
                for dc in range(cell_size):
                    pixels[column * cell_size + dc, row * cell_size + dr] = PATH_COLOR

    img.save(filename)

def _distance(a: tuple[int, ...], b: tuple[int, ...]) -> int:
    """The square of the Euclidean distance between colors"""
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _border_lines(pixels, width, height):
    """Find points on border"""
    yield [pixels[x, 0] for x in range(width)]
    yield [pixels[x, height - 1] for x in range(width)]
    yield [pixels[0, y] for y in range(height)]
    yield [pixels[width - 1, y] for y in range(height)]


def _nearest_color(px, palette):
    """Find color in pallette by min variance"""
    return min(palette, key=lambda c: _distance(c, px))


def _snap_cell_size(estimate: int, width: int, height: int) -> int:
    """Nearest div to estimation gcd(width, height)"""
    g = gcd(width, height)
    divisors = set()
    for d in range(1, isqrt(g) + 1):
        if g % d == 0:
            divisors.add(d)
            divisors.add(g // d)
    return min(divisors, key=lambda d: abs(d - estimate))


def _detect_cell_size(pixels, width: int, height: int) -> int:
    """Scan cell size in image by size of end square"""
    palette = list(COLOR_TO_VAL)
    special = {COLORS[LabCelTp.ENTER.value], COLORS[LabCelTp.FINAL.value]}

    best = 0
    for line in _border_lines(pixels, width, height):
        run = 0
        for px in line:
            if _nearest_color(px, palette) in special:
                run += 1
                best = max(best, run)
            else:
                run = 0

    if not best:
        raise ValueError("bad image: enter or final not in border")
    return best


def _fix_cell_size(cell_size: int, width: int, height: int) -> int:
    """Nearest div to gcd(width, height) к cell_size"""
    g = gcd(width, height)
    divisors = [div for div in range(1, g + 1) if g % div == 0]

    return min(divisors, key=lambda div: abs(div - cell_size))


def load_maze_image(filename: str, cell_size: Optional[int] = None):
    """
    Load maze from image func, can scan cell size and fix that value
    if necessary
    """
    if not isinstance(filename, str):
        raise TypeError("filename must be str")

    if cell_size is not None and cell_size < 1:
        raise ValueError("cell_size must be >= 1")

    try:
        img = Image.open(filename).convert("RGB")

    except Exception as e:
        raise ValueError("Read file error") from e

    width, height = img.size
    pixels = img.load()

    auto_flag = False

    if not cell_size:
        cell_size = _snap_cell_size(
            _detect_cell_size(pixels, width, height), width, height)
        auto_flag = True

    if width % cell_size or height % cell_size:
        if not auto_flag:
            raise ValueError(
                f"cell_size={cell_size} doesn't divide sizes {width}x{height}")

        cell_size = _fix_cell_size(cell_size, width, height)

    cols, rows = width // cell_size, height // cell_size

    walls = []
    for row in range(rows):
        walls_row = []
        for column in range(cols):
            px = pixels[column * cell_size + cell_size // 2,
                        row * cell_size + cell_size // 2]
            best = min(COLOR_TO_VAL, key=lambda c: _distance(c, px))
            walls_row.append(COLOR_TO_VAL[best])
        walls.append(walls_row)
    return walls
