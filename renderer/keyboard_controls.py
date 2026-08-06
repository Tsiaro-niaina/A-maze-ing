from renderer.animation_phases import AnimationPhases


class KeyboardControls(AnimationPhases):
    def on_key(self, keycode: int, d: object) -> None:
        """Handles keyboard events with either X11 input code and keycode"""
        state = self.animation_state
        if keycode == 113:
            self.mlx.mlx_loop_exit(self.mlx_connection)
        elif keycode == 65435 or keycode == 51:
            if state["phase"] == "recolor_grind":
                state["pending"] = "recolor_grind"
            if state["phase"] != "done":
                return
            state["pending"] = "recolor_grind"
        elif keycode == 65433 or keycode == 50:
            if state["phase"] == "solve":
                self.solve_power()
                state["pending"] = "solve"
            if state["phase"] != "done":
                return
            self.solve_power()
            state["pending"] = "solve"
        elif keycode == 65436 or keycode == 49:
            state["pending"] = "re_generate"
            self.mlx.mlx_loop_exit(self.mlx_connection)
        elif keycode == 53 or keycode == 65437:
            if state["phase"] == "bonus":
                self.bonus_power()
                state["pending"] = "bonus"
            if state["phase"] != "done":
                return
            self.bonus_power()
            state["pending"] = "bonus"
        elif keycode == 52 or keycode == 65430:
            if state["phase"] == "bot":
                state["pending"] = "bot"
            if state["phase"] != "done":
                return
            state["pending"] = "bot"
        elif keycode == 48 or keycode == 65438:
            self.boucle_42()
        elif keycode == 65361:
            if self.not_bot():
                self.move_player(-1, 0)
        elif keycode == 65363:
            if self.not_bot():
                self.move_player(1, 0)
        elif keycode == 65362:
            if self.not_bot():
                self.move_player(0, -1)
        elif keycode == 65364:
            if self.not_bot():
                self.move_player(0, 1)

    def on_close(self, d: object) -> None:
        """Cleanly closes the MLX loop via the ✕ button."""
        self.mlx.mlx_loop_exit(self.mlx_connection)
