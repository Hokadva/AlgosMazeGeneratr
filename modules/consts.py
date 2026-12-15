"""Consts file"""
from enum import Enum


class LabCelTp(Enum):
    """Enum types of maze cells"""
    OPEN_ROOM = 0
    WALL = 1
    ENTER = 2
    FINAL = 3


labirynt_symbols = {
    LabCelTp.OPEN_ROOM.value: " ",
    LabCelTp.WALL.value: "#",
    LabCelTp.ENTER.value: "S",
    LabCelTp.FINAL.value: "E"
}

symbol_to_lab = {value: key for key, value in labirynt_symbols.items()}

MIN_WEIGHT = 1
MAX_WEIGHT = 1000

COLORS = {
    LabCelTp.WALL.value: (0, 0, 0),
    LabCelTp.OPEN_ROOM.value: (255, 255, 255),
    LabCelTp.ENTER.value: (0, 200, 0),
    LabCelTp.FINAL.value: (200, 0, 0),
}
PATH_COLOR = (0, 100, 255)
COLOR_TO_VAL = {
    value: key for key, value in COLORS.items()}
COLOR_TO_VAL[PATH_COLOR] = LabCelTp.OPEN_ROOM.value
DEFAULT_VARIANCE = 30

OFFSETS = ((1, 0), (-1, 0), (0, 1), (0, -1))
