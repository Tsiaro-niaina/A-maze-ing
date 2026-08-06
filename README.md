*This project has been created as part of the 42 curriculum by safiraja, rmandimb.*

# A-Maze-ing

## Description
A-Maze-ing is a maze generation project created for the 42 curriculum. Its goal is to produce configurable mazes using a structured input file and to support both terminal output and optional graphical display. The project is organized to separate configuration parsing, maze generation logic, and display handling.

The main objective is to demonstrate algorithmic design, configuration-based execution, and reusable code structure for a maze generator. The project can be extended later with multiple generation algorithms, solver support, and different output modes.

## Instructions
1. Ensure you have Python 3 installed.
2. Place the maze configuration in `config.txt`.
3. Run the generator with:
   ```bash
   python3 a_maze_ing.py config.txt
   ```
   or
   ```bash
   make run
   ```
4. Follow the legend_lines on the mlx output and terminal. Like this:
   ```bash
      0: Color animation on 42
      1: Re_generate a new maze
      2: Show/Hide  path from entry to exit
      3: Recolor the maze
      4: Auto-play, Pause/Play
      5: Solve, Show/Hide path
      Arrows: Move the player
      q: Quit
   ```

> Note: This repository currently defines the project structure and README requirements. The actual Python implementation files are expected to be in `a_maze_ing.py` and `mlx.py`.

### Config File Structure
The configuration file is a plain-text key-value file. The complete format is:

```text
WIDTH=30
HEIGHT=30
ENTRY=0,0
EXIT=29,29
OUTPUT_FILE=maze.txt
SEED=
```

- `WIDTH` and `HEIGHT`: dimensions of the maze grid.
- `ALGORITHM`: maze generation algorithm to use.
- `SEED`: optional integer seed for reproducible mazes.
- `START` and `END`: coordinates for maze entrance and exit.

Comments may be supported using `#` at the start of a line.

### Maze Generation Algorithm
The chosen algorithm is ***recursive backtracking*** (depth-first search maze generation).

### Why this algorithm?
- It is simple to implement and easy to understand.
- It produces a perfect maze with a single unique path between any two cells.
- It is efficient for medium-sized mazes and adaptable to both text and graphical output.
- It can be extended to support multiple generation strategies later.


### Solver Algorithm
We chose algorithm ***BFS (Breadth-First Search*** / parcours en largeur) is a graph/grid traversal algorithm that explores level by level, guaranteeing the shortest path in an unweighted graph.
### Why this algorithm?
-  BFS always guarantees the shortest path in an unweighted maze.
- It never loops indefinitely, because each cell is visited only once.
- Its complexity remains low and predictable, so it can be solved quickly, even for an entire maze.
- It easily accommodates additional rules, such as prohibiting a blocked area.

### Reusable Code and Design
The following parts are designed to be reusable:
- Configuration parser: reads `config.txt`, validates values, and returns a parameter set.
- Maze data model: stores the grid, walls, and path geometry independently of display logic.
- Generation engine: the recursive backtracking algorithm can be replaced with another algorithm without changing the rest of the code.
- Display interface: terminal rendering and `mlx` rendering are separate, so a new renderer can be added easily.

This separation means the maze generator can be reused in other projects such as games, pathfinding demonstrations, or procedural content generators.

### Features
- Configurable maze dimensions and appearance
- Optional seed-based reproducibility
- Modular architecture separating configuration, generation, and display
- Support for terminal output and planned graphical display

## Resources
- Python 3 documentation: https://docs.python.org/3/
- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Recursive backtracking guide: https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking
- 42 curriculum style and project documentation guidance

### AI Usage
AI was used to help structure this README

## Contribution Team
- **Team member**: safiraja
- **Role**: project lead, planner, tester.
- **Team member**: rmandimb
- **Role**: researching for mlx, implemented rich module for terminal decoration, debugger

### Planning and evolution
- Initial plan: define a maze configuration format, choose a simple generation algorithm, and implement a cleanup-ready structure.
- Evolved plan: add optional display support, separate logic from rendering, and document the design thoroughly.
- Final plan: create a README covering all required sections, describe algorithm choice, and include a reusable architecture.

### What worked well
- Clear separation of concerns between configuration, generation, and display.
- The recursive backtracking algorithm is a strong base for maze projects.
- Writing a detailed README early helps align implementation and evaluation.

### What could be improved
- Add additional generation algorithms like Prim's or Kruskal's.
- Implement a full graphical view using `mlx.py` or another library.
- Add a maze solver and more interactive usage examples.

### Tools used
- VS Code for editing and documentation
- Python 3 for the intended implementation
- Git for version control and project management
- AI assistance for README structure and documentation planning


## Packaging (pip installation) for reusable Code 
The reusable module (code and documentation) must be distributed as a single file suitable for installation via `pip`.

- The package must be named `mazegen-*`.
- The built package file must be located at the root of the Git repository.
- Both `.tar.gz` (source distribution) and `.whl` (wheel) extensions are allowed, as generated by the standard Python build tools.
- Example of a full filename: `mazegen-1.0.0-py3-none-any.whl`.
- All elements required to build the package (source layout, `pyproject.toml`/`a_maze_ing.py.py`, metadata, etc.) must be present in the Git repository.


Typical build steps:
```bash
python3 -m venv venv
source venv/bin/activate
pip install poetry
poetry init
poetry build
```

This produces the `.tar.gz` and `.whl` files in the `dist/` directory; the resulting artifact must then be copied to the root of the repository.

Remove the directory **mazegen**
```bash
cd dist
pip install mazegen-1.0.0-py3-none-any.whl
pip install mlx-2.2-py3-none-any.whl
```

Running:

```bash
python3 a_maze_ing.py config.txt
```