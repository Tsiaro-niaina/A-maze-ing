from renderer.drawing import MazeDrawer


class PlayerMotion(MazeDrawer):
    """
    Player and bot movement: solving from the player's position,
    stepping the player one cell, and letting the bot replay a
    solved path automatically.
    """

    def solve_player(self) -> tuple[list[tuple[int, int]], int]:
        """
        Recomputes the BFS path from the player's current position
        to exit_point via maze.solver().

        Returns:
            tuple[list[tuple[int, int]], int]: The path as a list of
                (x, y) coordinates and its length - 1
                (number of steps to travel).
        """
        p_path = self.maze.solver(
            f"{self.animation_state['player_x']},"
            f"{self.animation_state['player_y']}",
            f"{self.exit_point['x']},{self.exit_point['y']}")
        p_total_solve: int = len(p_path) - 1
        return (p_path, p_total_solve)

    def move_player(self, dx: int, dy: int) -> None:
        """
        Moves the player one cell in direction (dx, dy).

        Checks the corresponding wall in cells before moving.
        Clears the solve if visible. Triggers re_generate if the
        player reaches exit_point.

        Args:
            dx (int): Horizontal move (-1 = west, 1 = east, 0 = none).
            dy (int): Vertical move (-1 = north, 1 = south, 0 = none).
        """
        if self.animation_state["solve_drawn"]:
            self.erase_solve()
        px: int = self.animation_state["player_x"]
        py: int = self.animation_state["player_y"]
        cell: dict[str, bool] = self.cells[py][px]

        can_move: bool = False
        if dx == 1 and not cell["E"]:
            can_move = True
        if dx == -1 and not cell["W"]:
            can_move = True
        if dy == 1 and not cell["S"]:
            can_move = True
        if dy == -1 and not cell["N"]:
            can_move = True

        if not can_move:
            return

        self.draw_cell(px, py, self.cells[py][px])
        self.draw_exit()

        self.animation_state["player_x"] = px + dx
        self.animation_state["player_y"] = py + dy

        self.draw_player()
        self.mlx.mlx_put_image_to_window(
            self.mlx_connection, self.window, self.image, 0, 0)
        if self.animation_state["player_x"] == self.exit_point["x"] and \
           self.animation_state["player_y"] == self.exit_point["y"]:
            self.mlx.mlx_loop_exit(self.mlx_connection)
            self.animation_state["pending"] = "re_generate"

    def bot_move(self, idx: int) -> None:
        """
        Automatically moves the player one step along current_path.
        Computes the direction between current_path[idx] and
        current_path[idx+1] then calls move_player with the
        corresponding direction. Called by the bot phase in render,
        slowed down by animation_state["bot_index"] which advances by
        0.1 steps (1 move every 10 frames).
        """
        path, _ = self.animation_state["current_path"]
        if not path:
            return
        x, y = path[idx]
        if len(path) > 1:
            nx, ny = path[idx + 1]
        else:
            self.mlx.mlx_loop_exit(self.mlx_connection)
            self.animation_state["pending"] = "re_generate"
            nx, ny = x, y
        dx = nx - x
        dy = ny - y
        if dx == -1:
            self.move_player(-1, 0)
        elif dx == 1:
            self.move_player(1, 0)
        elif dy == -1:
            self.move_player(0, -1)
        elif dy == 1:
            self.move_player(0, 1)

    def not_bot(self) -> bool:
        """
        Checks whether the player can take control of movement.
        Interrupts the bot if the bot phase is active by triggering
        pending = "bot", allowing the player to regain control
        immediately. Blocks movement if another animation phase
        is in progress (phase != "done").
        """
        if self.animation_state["phase"] == "bot":
            self.animation_state["pending"] = "bot"
            return True
        elif self.animation_state["phase"] != "done":
            return False
        return True
