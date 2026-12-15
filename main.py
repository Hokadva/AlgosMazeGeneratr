"""CLI for generating, saving, loading, and solving mazes"""
#pylint: disable = W0707
import argparse
import sys
from pathlib import Path
from typing import Optional

from modules.drawlab import load_maze_image, save_maze_image
from modules.maze import Maze, MazeException

_ALLOWED_EXT = (".png", ".jpg", ".jpeg")


def _positive_int(value: str) -> int:
    """A positive integer parser for argparse"""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Value isn't integer: {value}")

    if number < 1:
        raise argparse.ArgumentTypeError(f"Value must be >= 1: {number}")

    return number


def _check_image_ext(filename: str) -> None:
    """Check the image file extension"""
    if not filename.lower().endswith(_ALLOWED_EXT):
        raise ValueError(
            f"There is only supported {', '.join(_ALLOWED_EXT)}: {filename}")


def _check_parent_dir(filename: str) -> None:
    """Check that the directory for the file exists"""
    parent = Path(filename).parent
    if parent and not parent.exists():
        raise FileNotFoundError(f"Dirrectory isn't exists: {parent}")


def _save_text(maze: Maze, filename: str) -> None:
    """Save the labyrinth to a text file"""
    _check_parent_dir(filename)
    with open(filename, "w", encoding="utf-8") as file:
        file.write(str(maze))


def _save_image(maze: Maze, filename: str, cell_size: int,
                path: Optional[list] = None) -> None:
    """Save maze to PNG/JPEG"""
    _check_image_ext(filename)
    _check_parent_dir(filename)
    save_maze_image(maze.walls, filename, cell_size=cell_size, path=path)


def _load_text(filename: str) -> Maze:
    """Load the labyrinth from a text file"""
    with open(filename, "r", encoding="utf-8") as file:
        content = file.read()
    maze = Maze()
    maze.scan_validate_maze_s(content)
    return maze


def _load_image(filename: str, cell_size: Optional[int] = None) -> Maze:
    """Load the maze from the image"""
    _check_image_ext(filename)
    walls = load_maze_image(filename, cell_size=cell_size)
    maze = Maze()
    maze.scan_validate_maze_w(walls)
    return maze


def _generate(height: int, width: int) -> Maze:
    """Generate a maze using the Prim's algorithm"""
    maze = Maze(height, width)
    maze.regenerate_maze()
    return maze


def _solve(maze: Maze) -> list:
    """Find the path from the entrance to the final"""
    return maze.find_answer()


def _print_path(path: list) -> None:
    """Output the path to stdout"""
    print("Path found:")
    for r, c in path:
        print(f"  ({r}, {c})")


def _cmd_generate(args: argparse.Namespace) -> int:
    """generate command"""
    maze = _generate(args.height, args.width)

    if args.text:
        _save_text(maze, args.text)
    if args.image:
        _save_image(maze, args.image, args.cell_size)

    if args.solve:
        path = _solve(maze)
        if not path:
            print("Error: path not found", file=sys.stderr)
            return 1
        if args.solution_image:
            _save_image(maze, args.solution_image, args.cell_size, path)
        _print_path(path)

    return 0


def _cmd_solve(args: argparse.Namespace) -> int:
    """solve command"""
    if args.text:
        try:
            maze = _load_text(args.text)
        except MazeException:
            print("Error reading the maze from the file")
            return 2

    elif args.image:
        try:
            maze = _load_image(args.image, args.cell_size)
        except MazeException:
            print("The maze dimensions is incorrect; enter them manually")
            return 2

    else:
        print("Error: specify --text or --image", file=sys.stderr)
        return 2

    path = _solve(maze)
    if not path:
        print("Error: path not found", file=sys.stderr)
        return 1

    _print_path(path)
    if args.solution_image:
        _save_image(maze, args.solution_image, args.cell_size, path)
    return 0


def _build_parser() -> argparse.ArgumentParser:
    """Build a CLI argument parser"""
    parser = argparse.ArgumentParser(
        prog="maze",
        description="Generation and solving of mazes",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate maze")
    gen.add_argument("height", type=_positive_int, help="the number of rooms vertically")
    gen.add_argument("width", type=_positive_int, help="the number of rooms horizontally")
    gen.add_argument("--text", metavar="FILE", help="save to a text file")
    gen.add_argument("--image", metavar="FILE", help="save in PNG/JPEG")
    gen.add_argument("--cell-size", type=_positive_int, default=20,
                     help="cell size in pixels (default: 20)")
    gen.add_argument("--solve", action="store_true", help="to find the way right away")
    gen.add_argument("--solution-image", metavar="FILE",
                     help="save the image with the path")
    gen.set_defaults(func=_cmd_generate)

    sol = sub.add_parser("solve", help="solve mathe")
    sol.add_argument("--text", metavar="FILE", help="load from a text file")
    sol.add_argument("--image", metavar="FILE", help="upload from PNG/JPEG")
    sol.add_argument("--cell-size", type=_positive_int, default=None,
                     help="cell size (for image; default is auto)")
    sol.add_argument("--solution-image", metavar="FILE",
                     help="save the image with the path")
    sol.set_defaults(func=_cmd_solve)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point"""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        return args.func(args)
    except FileNotFoundError as error:
        print(f"Error: file not found {error}", file=sys.stderr)
        return 2
    except (TypeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"Input/output error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    main()
