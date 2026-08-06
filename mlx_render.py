from typing import Callable, Optional

from mazegen.maze_build import MazeGenerator
from renderer import MazeRenderer


def display_maze(
        maze: MazeGenerator,
        regenerate: Optional[Callable[[], MazeGenerator]] = None) -> bool:
    """
    Renders the maze using MLX and handles all user interactions.
    Args:
        maze (MazeGenerator): MazeGenerator instance used to regenerate
            the maze and recompute the solver. Provides the grid,
            dimensions, path, entry/exit points and BFS rings
            via maze.take_all().
        regenerate (Callable[[], MazeGenerator] | None): Called to
            build a fresh maze whenever one is requested (key 1, or
            reaching the exit), reusing the same MLX window instead
            of opening a new one
    """
    return MazeRenderer(maze, regenerate).run()
