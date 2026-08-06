from mlx import Mlx  # type: ignore
import color
from typing import Any
from mazegen.maze_build import MazeGenerator

MIN_WINDOW_WIDTH = 480
MAZE_MAX_WIDTH = 1000
MAZE_MAX_HEIGHT = 700
LEGEND_HEIGHT = 200
LEGEND_LINE_HEIGHT = 18
LEGEND_TOP_MARGIN = 20
LEGEND_TEXT_COLOR = 0xFFFFFF


class MazeRendererCore:
    def __init__(self, maze: MazeGenerator) -> None:
        """
        maze (MazeGenerator): MazeGenerator instance used to
            regenerate the maze and recompute the solver. Provides
            the grid, dimensions, path, entry/exit points and BFS
            rings via maze.take_all().
        """
        self.background_color: int = color.color["black"]
        self.exit_color:       int = color.color["blood_red"]
        self.legend_text_color: int = LEGEND_TEXT_COLOR
        self.mlx:            Mlx = Mlx()
        self.mlx_connection: Any = None
        self.window:         Any = None
        self.image:          Any = None
        self.bytes_per_line: int = 0
        self.bits_per_pixel: int = 0
        self.pixel_buffer:   Any = None

        self.maze:          MazeGenerator = maze
        self.cells:         list[list[dict[str, bool]]] = []
        self.dimensions:    dict[str, int] = {}
        self.initial_path:  list[tuple[int, int]] = []
        self.entry_point:   dict[str, int] = {}
        self.exit_point:    dict[str, int] = {}
        self.bfs_rings:     list[list[tuple[int, int]]] = []
        self.cell_size:     int = 0
        self.wall_thickness: int = 0
        self.total_rings:   int = 0
        self.solve_speed:   int = 0
        self.total_solve_steps: int = 0
        self.wall_color_cycle:    Any = None
        self.solve_color_cycle:   Any = None
        self.corner_color_cycle:  Any = None
        self.corner_reveal_cycle: Any = None
        self.animation_state: dict[str, Any] = {}
        self.window_width:  int = 0
        self.window_height: int = 0
        self.image_width:   int = 0
        self.image_height:  int = 0
        self.legend_top:    int = 0
        self.legend_lines:  list[str] = []
        self.load_maze(maze)

    def _build_legend_lines(self) -> list[str]:
        return [
                "0: Color animation on 42 ",
                "1: Re_generate a new maze ",
                "2: Show/Hide  path from entry to exit ",
                "3: Recolor the maze ",
                "4: Auto-play, Pause/Play ",
                "5: Solve, Show/Hide path ",
                "Arrows: Move the player ",
                "q: Quit",
                "",
                f"width: {self.dimensions['WIDTH']}    "
                f"height: {self.dimensions['HEIGHT']}    "
                f"entry: {self.entry_point['x']},{self.entry_point['y']}    "
                f"exit: {self.exit_point['x']},{self.exit_point['y']}",
            ]

    def load_maze(self, maze: MazeGenerator) -> None:
        """
        (Re)loads maze data into an already-set-up renderer.
        Recomputes every attribute that depends on the maze itself
        (cells, dimensions, entry/exit, cell_size, color cycles,
        animation_state, window size, legend text...).
        """
        self.maze = maze
        self.cells, self.dimensions, self.initial_path, \
            self.entry_point, self.exit_point, self.bfs_rings = \
            maze.take_all()

        self.cell_size = self._compute_cell_size()
        self.wall_thickness = max(1, self.cell_size // 10)
        self.total_rings = len(self.bfs_rings)
        self.solve_speed = max(
            1, (len(self.initial_path) - 1) // (2 * 60))
        self.total_solve_steps = len(self.initial_path) - 1

        self.wall_color_cycle = color.generate_grid_color()
        self.solve_color_cycle = color.generate_solve_color()
        self.corner_color_cycle = color.generate_color_42()
        self.corner_reveal_cycle = color.generate_xy_42(
            self.dimensions["WIDTH"], self.dimensions["HEIGHT"])

        self.animation_state = {
            "current_path": tuple[list[tuple[int, int]], int],
            "phase":        "grid",
            "ring_index":   0,
            "solve_index":  0,
            "grid_index":   0,
            "wall_color":   color.color["ocean_blue"],
            "solve_color":  color.color["aqua_green"],
            "color_42":     color.color["br_10"],
            "pending":      None,
            "player_x":     self.entry_point["x"],
            "player_y":     self.entry_point["y"],
            "solve_drawn":  False,
            "boucle_42": False,
            "index_42": 18.0,
            "bonus_index": 0,
            "bonus_drawn": False,
            "legend_drawn": False,
            "bot": 0.0
        }

        maze_pixel_width:  int = self.dimensions["WIDTH"] * self.cell_size
        maze_pixel_height: int = self.dimensions["HEIGHT"] * self.cell_size
        self.image_width = maze_pixel_width
        self.image_height = maze_pixel_height
        self.window_width = max(maze_pixel_width, MIN_WINDOW_WIDTH)
        self.window_height = maze_pixel_height + LEGEND_HEIGHT
        self.legend_top = maze_pixel_height
        self.legend_lines = self._build_legend_lines()

    def _compute_cell_size(self) -> int:
        wid = self.dimensions["WIDTH"]
        hei = self.dimensions["HEIGHT"]
        cell = min(MAZE_MAX_WIDTH // wid, MAZE_MAX_HEIGHT // hei)
        return max(cell, 1)
