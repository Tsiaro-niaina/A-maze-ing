from mazegen.maze_solve import SolveMixin


class ExportMixin(SolveMixin):

    def make_file(self, output_file: str) -> None:
        """
        Serializes the solved maze to a text file.

        The file format expected by the mlxlib frontend is:
        - One hex character per cell per row (N=1, E=2, S=4, W=8 bitmask).
        - A blank line followed by the entry coordinate ``'x,y'``.
        - The exit coordinate ``'x,y'``.
        - The solution path as a string of cardinal directions (e.g.
          ``'EENSWW'``).

        """
        if not self._solve:
            raise RuntimeError(
                "The maze must be solved using the 'solver(...)' method first."
            )
        try:
            open(output_file, "w")
        except Exception:
            raise FileNotFoundError(f"Invalid output_file: '{output_file}'"
                                    " cannot be opened for writing.")

        def cell_to_hexa(cell: dict[str, bool]) -> str:
            """
            Encodes a cell's wall state as a single hex character.

            Uses a 4-bit bitmask: N=1, E=2, S=4, W=8.
            """
            value = 0
            if cell["N"]:
                value |= 1
            if cell["E"]:
                value |= 2
            if cell["S"]:
                value |= 4
            if cell["W"]:
                value |= 8
            return (hex(value)[2:].upper())
        with open(output_file, 'w') as file:
            for y in range(self._height):
                row = ""
                for x in range(self._width):
                    row += cell_to_hexa(self._full_grid[y][x])
                file.write(row + "\n")
            path_direction = []
            i = 0
            for i in range(len(self._solve) - 1):
                current = self._solve[i]
                next = self._solve[i + 1]

                dx = next[0] - current[0]
                dy = next[1] - current[1]
                if dx == 1:
                    path_direction.append("E")
                elif dx == -1:
                    path_direction.append("W")
                elif dy == 1:
                    path_direction.append("S")
                elif dy == -1:
                    path_direction.append("N")
            path_str = "".join(path_direction)
            print(
                f"\n{self._axe_entry['x']},{self._axe_entry['y']}", file=file)
            print(f"{self._axe_exit['x']},{self._axe_exit['y']}", file=file)
            file.write(path_str)

    def take_all(self) -> tuple[
            list[list[dict[str, bool]]],
            dict[str, int], list[tuple[int, int]],
            dict[str, int], dict[str, int],
            list[list[tuple[int, int]]]]:
        """
        Returns all maze data in a single call for the frontend.

        Calls ``bfs_wave()`` automatically if the rings have not been
        computed yet. Raises if the maze has not been solved first.

        """
        if not self._solve:
            raise RuntimeError(
                "The maze must be solved using the 'solver(...)' method first."
            )
        if not self._rings:
            self.bfs_wave()
        area_dims: dict[str, int] = {}
        area_dims["HEIGHT"] = self._height
        area_dims["WIDTH"] = self._width
        return (
            self._full_grid,
            area_dims,
            self._solve,
            self._axe_entry,
            self._axe_exit,
            self._rings)
