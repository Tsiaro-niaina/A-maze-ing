from renderer.player_motion import PlayerMotion


class AnimationPhases(PlayerMotion):
    def boucle_42(self) -> None:
        """
        Toggles the 42 block animation (on/off).
        When enabled, 42 blocks are redrawn cell by cell each cycle
        via index_42 in render. Accessible via key 0 or called
        automatically at the end of a phase (grid, recolor_grid,
        solve, bonus).
        """
        self.animation_state["boucle_42"] = \
            False if self.animation_state["boucle_42"] else True

    def bonus_power(self) -> None:
        """Toggles the bonus_drawn flag (on/off)."""
        self.animation_state["bonus_drawn"] = \
            False if self.animation_state["bonus_drawn"] else True

    def solve_power(self) -> None:
        """Toggles the solve_drawn flag (on/off)."""
        self.animation_state["solve_drawn"] = \
            False if self.animation_state["solve_drawn"] else True

    def start_grid_anim(self) -> None:
        """
        Resets everything and starts the BFS wave animation from scratch.
        The 42 blocks are not drawn immediately — boucle_42 is enabled
        from the start and the index_42 animation in render draws the
        42 blocks cell by cell over the first frames.
        """
        self.clear_screen()
        self.animation_state["current_path"] = \
            (self.initial_path, self.total_solve_steps)
        self.animation_state["ring_index"] = 0
        self.animation_state["solve_index"] = 0
        self.animation_state["grid_index"] = 0
        self.animation_state["phase"] = "grid"
        self.animation_state["player_x"] = self.entry_point["x"]
        self.animation_state["player_y"] = self.entry_point["y"]
        self.animation_state["solve_drawn"] = False
        self.animation_state["boucle_42"] = True
        self.animation_state["index_42"] = 0.0
        self.animation_state["bonus_index"] = 0
        self.animation_state["bonus_drawn"] = False
        self.animation_state["bot_index"] = 0
        self.animation_state["legend_drawn"] = False

    def reset_solve(self) -> None:
        """
        Recomputes the BFS path from the player's current position,
        clears the screen, redraws the entire grid and repositions
        player and exit. Resets solve, bonus and bot indexes to 0.
        """
        self.animation_state["current_path"] = self.solve_player()
        self.animation_state["solve_index"] = 0
        self.animation_state["bonus_index"] = 0
        self.animation_state["bot_index"] = 0
        self.clear_screen()
        self.redraw_grid()
        self.draw_entry_exit()

    def start_recolor_grid(self) -> None:
        """
        Starts the recolor_grid phase: redraws walls row by row
        from top to bottom with the new wall_color.
        """
        self.animation_state["phase"] = "recolor_grid"
        self.animation_state["grid_index"] = 0
        self.animation_state["solve_drawn"] = False

    def render(self, d: object) -> None:
        """Main game loop called every frame by mlx_loop_hook."""
        state = self.animation_state
        if True:
            if state["boucle_42"] and state["index_42"] == 18:
                state["index_42"] = 0.0
                state["color_42"] = next(self.corner_color_cycle)
            if not state["boucle_42"] and state["index_42"] == 0.0:
                self.draw_42()

            if state["index_42"] != 18:
                if state["index_42"] % 1 == 0:
                    x, y = next(self.corner_reveal_cycle)
                    self.draw_walls(
                        x * self.cell_size, y * self.cell_size,
                        x * self.cell_size + self.cell_size,
                        y * self.cell_size + self.cell_size,
                        state["color_42"]
                    )
                state["index_42"] = round(state["index_42"] + 1.0, 2)

            if state["pending"] == "recolor_grind":
                state["wall_color"] = next(self.wall_color_cycle)
                state["pending"] = None
                self.start_recolor_grid()
                return

            if state["pending"] == "solve":
                if state["solve_drawn"]:
                    state["solve_color"] = next(self.solve_color_cycle)
                state["pending"] = None
                state["phase"] = "solve"
                state["bonus_drawn"] = False
                self.reset_solve()
                return

            if state["pending"] == "bonus":
                state["pending"] = None
                state["phase"] = "bonus"
                state["solve_drawn"] = False
                self.reset_solve()
                return

            if state["pending"] == "bot":
                state["pending"] = None
                state["boucle_42"] = True
                if state["phase"] == "bot":
                    state["phase"] = "done"
                    self.boucle_42()
                    return
                state["phase"] = "bot"
                state["current_path"] = self.solve_player()
                state["bot_index"] = 0
                return

            if state["phase"] == "grid":
                idx: int = state["ring_index"]
                if idx >= self.total_rings:
                    state["phase"] = "done"
                    self.draw_entry_exit()
                    self.boucle_42()
                else:
                    for cx, cy in self.bfs_rings[idx]:
                        self.draw_cell(cx, cy, self.cells[cy][cx])
                    state["ring_index"] += 1

            elif state["phase"] == "bot":
                if state["bot_index"] % 1 == 0:
                    idx = int(state["bot_index"])
                    self.bot_move(idx)
                state["bot_index"] = round(state["bot_index"] + 0.1, 1)

            elif state["phase"] == "bonus":
                state["boucle_42"] = True
                if not state["bonus_drawn"]:
                    state["phase"] = "done"
                    self.erase_solve()
                for _ in range(1):
                    idx = state["bonus_index"]
                    _, total_solve = state["current_path"]
                    if idx >= total_solve or not state["bonus_drawn"]:
                        state["phase"] = "done"
                        self.boucle_42()
                        if idx >= total_solve:
                            state["pending"] = "bot"
                        break
                    self.draw_solve_play(idx)
                    state["bonus_index"] += 1

            elif state["phase"] == "recolor_grid":
                state["boucle_42"] = True
                y = state["grid_index"]
                if y >= self.dimensions["HEIGHT"]:
                    state["phase"] = "done"
                    self.draw_entry_exit()
                    self.boucle_42()
                else:
                    for x in range(self.dimensions["WIDTH"]):
                        cell: dict[str, bool] = self.cells[y][x]
                        if not (cell["N"] and cell["S"] and
                                cell["W"] and cell["E"]):
                            self.draw_cell(x, y, cell)
                    state["grid_index"] += 1

            elif state["phase"] == "solve":
                state["boucle_42"] = True
                if not state["solve_drawn"]:
                    state["phase"] = "done"
                    self.erase_solve()
                for _ in range(self.solve_speed):
                    idx = state["solve_index"]
                    _, total_solve = state["current_path"]
                    if idx >= total_solve or not state["solve_drawn"]:
                        state["phase"] = "done"
                        self.boucle_42()
                        break
                    self.draw_solve_step(idx)
                    state["solve_index"] += 1

            self.mlx.mlx_put_image_to_window(
                self.mlx_connection, self.window, self.image, 0, 0)
            if not self.animation_state["legend_drawn"]:
                self.draw_legend()
                self.animation_state["legend_drawn"] = True
