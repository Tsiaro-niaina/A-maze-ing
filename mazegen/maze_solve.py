from collections import deque

from mazegen.maze_carve import CarveMixin


class SolveMixin(CarveMixin):

    def solver(self, axe_entry: str, axe_exit: str) -> list[tuple[int, int]]:
        """
        Finds the shortest path through the maze using BFS.

        Validates and stores the entry and exit coordinates, then runs a
        breadth-first search that only crosses open walls and never enters
        the 42 block. The result is stored in ``_solve`` and returned.

        If the grid has not been generated yet, ``generate()`` is called
        automatically before solving.
        """
        if not self._full_grid:
            self.generate()

        def bfs(start_x: int, start_y: int, exit_x: int, exit_y: int
                ) -> list[tuple[int, int]]:
            """
            Runs BFS from start to exit and returns the shortest path.

            Args:
                start_x (int): Column of the entry cell.
                start_y (int): Row of the entry cell.
                exit_x (int): Column of the exit cell.
                exit_y (int): Row of the exit cell.
            """
            def get_way(
                way: dict[tuple[int, int], tuple[int, int]],
                x_start: int,
                y_start: int,
                x_target: int,
                y_target: int
            ) -> list[tuple[int, int]]:
                """
                Reconstructs the path by walking the parent dict backwards.

                Args:
                    way (dict[tuple[int, int], tuple[int, int]]): Maps each
                        visited cell to the cell it was reached from.
                    x_start (int): Column of the start cell.
                    y_start (int): Row of the start cell.
                    x_target (int): Column of the target cell.
                    y_target (int): Row of the target cell.
                """
                path = []
                current = (x_target, y_target)
                while current != (x_start, y_start):
                    if current not in way:
                        return []
                    path.append(current)
                    current = way[current]
                path.append((x_start, y_start))
                path.reverse()
                return path

            res: list[tuple[int, int]] = []
            way: dict[tuple[int, int], tuple[int, int]] = {}
            visited_bfs: list[list[bool]] = [
                [False]*self._width for _ in range(self._height)
            ]
            queu = deque([(start_x, start_y)])
            visited_bfs[start_y][start_x] = True
            while queu:
                cur_x, cur_y = queu.popleft()
                if cur_x == exit_x and cur_y == exit_y:
                    res = get_way(way, start_x, start_y, exit_x, exit_y)
                    self._solve = res
                    return self._solve

                for dx, dy in self.directions:
                    nx = cur_x + dx
                    ny = cur_y + dy

                    if 0 <= nx < self._width and 0 <= ny < self._height:
                        case = self._full_grid[cur_y][cur_x]
                        allowed = False

                        if dx == 1:
                            allowed = not case["E"]
                        elif dx == -1:
                            allowed = not case["W"]
                        elif dy == 1:
                            allowed = not case["S"]
                        elif dy == -1:
                            allowed = not case["N"]

                        if not allowed:
                            continue
                        if not visited_bfs[ny][nx] and not self.axe_42(nx, ny):
                            visited_bfs[ny][nx] = True
                            way[(nx, ny)] = (cur_x, cur_y)
                            queu.append((nx, ny))
            return res
        self.validate_axe_xy(axe_entry, axe_exit)
        return bfs(self._axe_entry["x"], self._axe_entry["y"],
                   self._axe_exit["x"], self._axe_exit["y"])

    def bfs_wave(self) -> list[list[tuple[int, int]]]:
        """
        Computes concentric rings of cells radiating from the maze center.

        Runs a BFS starting from the center of the grid, grouping each cell
        by its shortest-path distance from the center. The result is a list
        of rings where ``rings[0]`` contains the center cell and
        ``rings[d]`` contains every cell exactly ``d`` steps away, used by
        the frontend to drive a ripple-reveal animation.

        Cells belonging to the 42 block are not skipped here since the
        block cells have no open walls and are therefore naturally
        unreachable by the BFS traversal.
        """
        if not self._full_grid:
            self.generate()
        visited_wave: list[list[bool]] = [
            [False] * self._width for _ in range(self._height)
        ]
        start_x = self._width // 2
        start_y = self._height // 2
        queue = deque([(start_x, start_y, 0)])
        visited_wave[start_y][start_x] = True

        while queue:
            cur_x, cur_y, dist = queue.popleft()

            if dist >= len(self._rings):
                self._rings.append([])
            self._rings[dist].append((cur_x, cur_y))

            for dx, dy in self.directions:
                nx = cur_x + dx
                ny = cur_y + dy

                if 0 <= nx < self._width:
                    if 0 <= ny < self._height:
                        cell = self._full_grid[cur_y][cur_x]
                        allowed = False

                        if dx == 1:
                            allowed = not cell["E"]
                        elif dx == -1:
                            allowed = not cell["W"]
                        elif dy == 1:
                            allowed = not cell["S"]
                        elif dy == -1:
                            allowed = not cell["N"]

                        if allowed and not visited_wave[ny][nx]:
                            visited_wave[ny][nx] = True
                            queue.append((nx, ny, dist + 1))

        return self._rings
