from typing import Callable, Optional
from mazegen.maze_build import MazeGenerator
from renderer.keyboard_controls import KeyboardControls


class MazeRenderer(KeyboardControls):
    """
    Renders a maze with MLX and handles all user interactions.

    See MazeRendererCore, MazeDrawer, PlayerMotion, AnimationPhases
    and KeyboardControls (in that inheritance order) for the rest of
    the behavior. run() lives here rather than in MazeRendererCore
    because it wires up start_grid_anim/render/on_key/on_close, which
    only exist once the whole chain is assembled.
    """

    def __init__(
            self, maze: MazeGenerator,
            regenerate: Optional[Callable[[], MazeGenerator]] = None
    ) -> None:
        super().__init__(maze)
        self._regenerate = regenerate

    def run(self) -> bool:
        """
        Opens the MLX window, starts the animation and blocks until
        the user closes the window or (with no regenerate callback)
        requests a new maze.
        As long as a regenerate callback was provided, requesting a
        new maze (key 1, or reaching the exit) does not close the
        window: load_maze() swaps in the new maze's data and the same
        MLX loop is re-entered, since minilibx does not support a
        second mlx_init() in the same process. The window/image are
        not recreated on regenerate, so this assumes every maze the
        regenerate callback returns has the same WIDTH/HEIGHT as the
        first one (true here since they all come from the same config
        file) — a differently-sized maze would draw out of the
        original image's bounds.
        """
        self.mlx_connection = self.mlx.mlx_init()
        self.window = self.mlx.mlx_new_window(
            self.mlx_connection, self.window_width, self.window_height,
            "A-Maze-ing")
        self.image = self.mlx.mlx_new_image(
            self.mlx_connection, self.image_width, self.image_height)
        self.pixel_buffer, self.bits_per_pixel, self.bytes_per_line, _ = \
            self.mlx.mlx_get_data_addr(self.image)

        self.mlx.mlx_loop_hook(self.mlx_connection, self.render, None)
        self.mlx.mlx_key_hook(self.window, self.on_key, None)
        self.mlx.mlx_hook(self.window, 33, 0, self.on_close, None)

        self.start_grid_anim()
        self.draw_legend()
        self.mlx.mlx_loop(self.mlx_connection)

        while self.animation_state["pending"] == "re_generate" \
                and self._regenerate is not None:
            self.load_maze(self._regenerate())
            self.start_grid_anim()
            self.mlx.mlx_loop(self.mlx_connection)

        self.mlx.mlx_destroy_image(self.mlx_connection, self.image)
        self.mlx.mlx_destroy_window(self.mlx_connection, self.window)
        self.mlx.mlx_release(self.mlx_connection)
        if self.animation_state["pending"] == "re_generate":
            return False
        return True
