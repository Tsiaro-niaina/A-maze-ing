from renderer.render_core import (
    MazeRendererCore, LEGEND_LINE_HEIGHT, LEGEND_TOP_MARGIN)


class MazeDrawer(MazeRendererCore):
    def draw_walls(
            self, x1: int, y1: int, x2: int, y2: int, color: int) -> None:
        """
        Draws a filled rectangle from (x1, y1) to (x2, y2) with color.
        Optimized: prepares an entire row in RAM (row_bytes) then
        writes it in a single operation per line instead of pixel
        by pixel, drastically reducing the number of operations on data.
        """
        if x2 <= x1 or y2 <= y1:
            return
        color_bytes: bytes = color.to_bytes(4, 'little')
        row_bytes:   bytes = color_bytes * (x2 - x1)
        for y in range(y1, y2):
            off = y * self.bytes_per_line + x1 * (self.bits_per_pixel // 8)
            self.pixel_buffer[off:off + len(row_bytes)] = row_bytes

    def clear_screen(self) -> None:
        """Fills the maze image with background_color (black)."""
        self.draw_walls(
            0, 0, self.image_width, self.image_height,
            self.background_color)

    def draw_circle(self, cx: int, cy: int, radius: int, color: int) -> None:
        """Draws a filled circle centered at (cx, cy)."""
        for dy in range(-radius, radius + 1):
            dx_max: int = int((radius ** 2 - dy ** 2) ** 0.5)
            for dx in range(-dx_max, dx_max + 1):
                x = cx + dx
                y = cy + dy
                if 0 <= x < self.image_width and 0 <= y < self.image_height:
                    off = y * self.bytes_per_line + \
                        x * (self.bits_per_pixel // 8)
                    self.pixel_buffer[off:off + 4] = color.to_bytes(
                        4, 'little')

    def draw_42(self) -> None:
        """
        Advances to the next corner_color_cycle color and instantly
        redraws all 42 blocks (cells with all 4 walls closed
        N/E/S/W = True) with this new color.
        """
        self.animation_state["color_42"] = next(self.corner_color_cycle)
        for y in range(self.dimensions["HEIGHT"]):
            for x in range(self.dimensions["WIDTH"]):
                cell = self.cells[y][x]
                if cell["N"] and cell["S"] and cell["W"] and cell["E"]:
                    self.draw_walls(
                        x * self.cell_size, y * self.cell_size,
                        x * self.cell_size + self.cell_size,
                        y * self.cell_size + self.cell_size,
                        self.animation_state["color_42"]
                    )

    def draw_cell(self, cx: int, cy: int, cell: dict[str, bool]) -> None:
        """
        Draw a single maze cell at grid position (cx, cy).
        Strategy:
            1. Paint the full square in wall_color (complete outline).
            2. Hollow the interior with background_color.
            3. Open passages (walls set to False) with background_color.
            4. Fix corners: erase the thick corner pixel when both
            adjacent walls are open and the shared neighbor confirms it.
        """
        px: int = cx * self.cell_size
        py: int = cy * self.cell_size

        if cell["N"] and cell["S"] and cell["W"] and cell["E"]:
            self.draw_walls(
                px, py, px + self.cell_size, py + self.cell_size,
                self.animation_state["color_42"])
            return

        self.draw_walls(
            px, py, px + self.cell_size, py + self.cell_size,
            self.animation_state["wall_color"])
        self.draw_walls(
            px + self.wall_thickness, py + self.wall_thickness,
            px + self.cell_size - self.wall_thickness,
            py + self.cell_size - self.wall_thickness,
            self.background_color
        )

        start: int = self.wall_thickness
        end:   int = self.cell_size - self.wall_thickness

        if not cell["N"]:
            self.draw_walls(
                px + start, py, px + end, py + self.wall_thickness,
                self.background_color)
        if not cell["S"]:
            self.draw_walls(
                px + start, py + self.cell_size - self.wall_thickness,
                px + end, py + self.cell_size, self.background_color)
        if not cell["W"]:
            self.draw_walls(
                px, py + start, px + self.wall_thickness, py + end,
                self.background_color)
        if not cell["E"]:
            self.draw_walls(
                px + end, py + start, px + self.cell_size, py + end,
                self.background_color)

        if not cell["N"] and not cell["W"]:
            if cy > 0 and not self.cells[cy - 1][cx]["W"]:
                self.draw_walls(
                    px, py, px + self.wall_thickness,
                    py + self.wall_thickness, self.background_color)
            if cx > 0 and not self.cells[cy][cx - 1]["N"]:
                self.draw_walls(
                    px, py, px + self.wall_thickness,
                    py + self.wall_thickness, self.background_color)

        if not cell["N"] and not cell["E"]:
            if cy > 0 and not self.cells[cy - 1][cx]["E"]:
                self.draw_walls(
                    px + end, py, px + self.cell_size,
                    py + self.wall_thickness, self.background_color)
            if cx < self.dimensions["WIDTH"] - 1 and \
                    not self.cells[cy][cx + 1]["N"]:
                self.draw_walls(
                    px + end, py, px + self.cell_size,
                    py + self.wall_thickness, self.background_color)

        if not cell["S"] and not cell["W"]:
            if cy < self.dimensions["HEIGHT"] - 1 and \
                    not self.cells[cy + 1][cx]["W"]:
                self.draw_walls(
                    px, py + end, px + self.wall_thickness,
                    py + self.cell_size, self.background_color)
            if cx > 0 and not self.cells[cy][cx - 1]["S"]:
                self.draw_walls(
                    px, py + end, px + self.wall_thickness,
                    py + self.cell_size, self.background_color)

        if not cell["S"] and not cell["E"]:
            if cy < self.dimensions["HEIGHT"] - 1 and \
                    not self.cells[cy + 1][cx]["E"]:
                self.draw_walls(
                    px + end, py + end, px + self.cell_size,
                    py + self.cell_size, self.background_color)
            if cx < self.dimensions["WIDTH"] - 1 and \
                    not self.cells[cy][cx + 1]["S"]:
                self.draw_walls(
                    px + end, py + end, px + self.cell_size,
                    py + self.cell_size, self.background_color)

    def draw_solve_step(self, i: int) -> None:
        """
        Draws the path segment between current_path[i] and
        current_path[i+1] through the center of both cells.
        """
        path, _ = self.animation_state["current_path"]
        x, y = path[i]
        nx, ny = path[i + 1]
        cx = x * self.cell_size + self.cell_size // 2
        cy = y * self.cell_size + self.cell_size // 2
        cnx = nx * self.cell_size + self.cell_size // 2
        cny = ny * self.cell_size + self.cell_size // 2
        dx = nx - x
        dy = ny - y
        color = self.animation_state["solve_color"]
        if dx != 0:
            self.draw_walls(min(cx, cnx), cy - 1, max(cx, cnx), cy + 1, color)
        if dy != 0:
            self.draw_walls(cx - 1, min(cy, cny), cx + 1, max(cy, cny), color)

    def draw_solve_play(self, i: int) -> None:
        """
        Draws a small circle on cell current_path[i] in bonus mode.
        Unlike draw_solve_step which traces a line between cells,
        this function marks each visited cell with a dot.
        """
        path, _ = self.animation_state["current_path"]
        x, y = path[i]
        radius: int = max(1, self.cell_size // 8)
        cx: int = x * self.cell_size + self.cell_size // 2
        cy: int = y * self.cell_size + self.cell_size // 2
        self.draw_circle(cx, cy, radius, self.animation_state["solve_color"])

    def draw_player(self) -> None:
        """
        Draws the player as a circle centered on their current cell.
        Uses solve_color to visually link the player to the displayed
        solution path.
        """
        radius: int = max(2, self.cell_size // 4)
        cx: int = self.animation_state["player_x"] * self.cell_size + \
            self.cell_size // 2
        cy: int = self.animation_state["player_y"] * self.cell_size + \
            self.cell_size // 2
        self.draw_circle(cx, cy, radius, self.animation_state["solve_color"])

    def draw_exit(self) -> None:
        """
        Draws the exit point as a blood_red circle centered on
        exit_point cell. Fixed color, never modified.
        """
        radius = max(2, self.cell_size // 4)
        cx = self.exit_point["x"] * self.cell_size + self.cell_size // 2
        cy = self.exit_point["y"] * self.cell_size + self.cell_size // 2
        self.draw_circle(cx, cy, radius, self.exit_color)

    def draw_entry_exit(self) -> None:
        """Draws the player and the exit point on top of the grid."""
        self.draw_player()
        self.draw_exit()

    def redraw_grid(self) -> None:
        """
        Instantly redraws the entire grid without animation.
        Used to cleanly erase the solve
        """
        for y in range(self.dimensions["HEIGHT"]):
            for x in range(self.dimensions["WIDTH"]):
                self.draw_cell(x, y, self.cells[y][x])

    def erase_solve(self) -> None:
        """
        Erases the solution path by redrawing the entire grid,
        resets solve_drawn to False, then redraws player and exit.
        """
        self.redraw_grid()
        self.animation_state["solve_drawn"] = False
        self.draw_entry_exit()

    def draw_legend(self) -> None:
        """
        Draws the key-bindings legend in the strip below the maze.
        Unlike the other draw_* methods, this writes directly to the
        window via mlx_string_put instead of the pixel_buffer. Since
        the image only covers the maze area (image_width/image_height,
        smaller than window_width/window_height), the per-frame image
        blit never overwrites this strip — so this only needs to be
        called once per maze (after start_grid_anim), not every frame.
        """
        x = 10
        y = self.legend_top + LEGEND_TOP_MARGIN
        for line in self.legend_lines:
            if line:
                self.mlx.mlx_string_put(
                    self.mlx_connection,
                    self.window, x, y,
                    self.legend_text_color, line)
            y += LEGEND_LINE_HEIGHT
