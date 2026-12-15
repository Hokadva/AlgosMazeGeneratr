# Maze Generator and Solver

This project generates mazes, saves and loads them in text or image format, and
finds a path from the entrance to the exit. Maze generation uses Prim's
algorithm, while solving uses breadth-first search (BFS).

## Features

- Generate rectangular mazes of a chosen size.
- Save a generated maze as a text file, PNG, or JPEG.
- Load and solve mazes from text or image files.
- Print the solution as a sequence of `(row, column)` coordinates.
- Optionally draw the solution over a generated or loaded maze image.
- Validate maze dimensions, borders, symbols, and image format.
- Detect the image cell size automatically when solving PNG or JPEG mazes.

## Project Structure

- `main.py` - command-line interface.
- `modules/maze.py` - maze generation, validation, text/image representation,
  and BFS pathfinding.
- `modules/drawlab.py` - maze image loading and saving.
- `modules/consts.py` - maze symbols, colors, weights, and directions.
- `tests/generate_test.py` - maze generation tests.
- `tests/solve_text.py` - maze solving and path validation tests.
- `conftest.py` - shared pytest fixture.

## Requirements

- Python 3.9 or newer.
- Pillow for PNG and JPEG support.
- pytest for running the tests.

Install the dependencies:

```powershell
py -m pip install Pillow pytest
```

Run commands from the project root.

## Running the Program

The general command format is:

```powershell
py main.py <command> [options]
```

Use `-h` or `--help` to see the available arguments:

```powershell
py main.py --help
py main.py generate --help
py main.py solve --help
```

### Generate a Maze

Dimensions specify the number of rooms vertically and horizontally. Both
dimensions must be positive. Maze sizes greater than `1 x 1` are required
because the entrance and exit must be placed on the border.

Print a generated maze only:

```powershell
py main.py generate 10 15
```

Save a generated maze as text:

```powershell
py main.py generate 10 15 --text maze.txt
```

Save a generated maze as an image:

```powershell
py main.py generate 10 15 --image maze.png
```

Choose the image cell size in pixels:

```powershell
py main.py generate 10 15 --image maze.jpg --cell-size 25
```

Generate a maze and solve it immediately:

```powershell
py main.py generate 10 15 --solve
```

Save both the maze and the solution image:

```powershell
py main.py generate 10 15 --text maze.txt --image maze.png --solve --solution-image solution.png
```

### Solve an Existing Maze

Solve a text maze:

```powershell
py main.py solve --text maze.txt
```

Save the solution over an image:

```powershell
py main.py solve --text maze.txt --solution-image solution.png
```

Solve an image maze. The cell size is detected automatically when it is omitted:

```powershell
py main.py solve --image maze.png
```

Specify the cell size when loading an image manually:

```powershell
py main.py solve --image maze.png --cell-size 25
```

Solve an image maze and save the result:

```powershell
py main.py solve --image maze.png --solution-image solution.png
```

The solver prints the route in coordinates like:

```text
Path:
  (0, 1)
  (0, 2)
  (1, 2)
```

Coordinates are `(row, column)` coordinates in the maze.

## Text Maze Format

A text maze is a rectangular grid containing these symbols:

- `#` - wall
- ` ` - open passage
- `S` - entrance
- `E` - exit

The entrance and exit must occupy valid room positions on the border. Example:

```text
 # # 
 # # 
S    
## # 
   #E
```

## Image Maze Format

PNG and JPEG images use the following colors:

- Black - wall
- White - open passage
- Green - entrance
- Red - exit
- Blue - solution path

For loading, pass `--cell-size` if automatic detection does not identify the
correct size.

## Running Tests

Run the complete test suite from the project root:

```powershell
py -m pytest
```

Run a test file separately:

```powershell
py -m pytest tests/generate_test.py
py -m pytest tests/solve_text.py
```

Run a single test:

```powershell
py -m pytest tests/generate_test.py::test_maze_dim
```

For additional pytest details:

```powershell
py -m pytest -v
```
