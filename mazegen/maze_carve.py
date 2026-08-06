import random
import sys

from mazegen.maze_base import MazeGeneratorBase

sys.setrecursionlimit(100000)


class CarveMixin(MazeGeneratorBase):

    def generate(self) -> list[list[dict[str, bool]]]:
        """
        Generates the maze using iterative-deepening DFS with backtracking.
        Carves passages from (0, 0) by recursively visiting unvisited
        neighbours in a randomly shuffled order and breaking the shared wall.
        Cells belonging to the 42 block are never entered or carved into.

        In imperfect mode (``self.perfect is False``), after the DFS a
        budget of ``_wall_break`` randomly selected intact interior walls
        are also broken to introduce cycles, without touching the 42 block.
        """
        self.create_grid()
        random.seed(self.seed)

        def break_wall(
            grid: list[list[dict[str, bool]]],
            x: int, y: int, nx: int, ny: int
        ) -> None:
            """
            Removes the wall between adjacent cells (x, y) and (nx, ny).

            Args:
                grid (list[list[dict[str, bool]]]): The maze grid to modify.
                x (int): Column of the source cell.
                y (int): Row of the source cell.
                nx (int): Column of the destination cell.
                ny (int): Row of the destination cell.
            """
            dx = nx - x
            dy = ny - y

            if dx == 1:
                grid[y][x]["E"] = False
                grid[ny][nx]["W"] = False
            elif dx == -1:
                grid[y][x]["W"] = False
                grid[ny][nx]["E"] = False
            elif dy == 1:
                grid[y][x]["S"] = False
                grid[ny][nx]["N"] = False
            elif dy == -1:
                grid[y][x]["N"] = False
                grid[ny][nx]["S"] = False

        def dfs(x: int, y: int) -> None:
            """
            Recursively carves passages via depth-first search.

            Marks the current cell visited, shuffles the four cardinal
            directions, and recurses into each unvisited neighbour that is
            not part of the 42 block, breaking the wall between them first.
            """
            self._visited[y][x] = True
            local_direction = self.directions.copy()
            random.shuffle(local_direction)
            for dx, dy in local_direction:
                nx = x + dx
                ny = y + dy

                if 0 <= nx < self._width and 0 <= ny < self._height:
                    if not self._visited[ny][nx]:
                        if not self.axe_42(nx, ny) and not self.axe_42(x, y):
                            break_wall(self._full_grid, x, y, nx, ny)
                            dfs(nx, ny)
        dfs(0, 0)
        if self.perfect:
            return self._full_grid
        intact_walls: list[tuple[int, int, int, int]] = []
        for y in range(self._height):
            for x in range(self._width):
                if self._full_grid[y][x]["E"] and x < self._width-1:
                    if not self.axe_42(x + 1, y) and not self.axe_42(x, y):
                        intact_walls.append((x, y, x + 1, y))
                if self._full_grid[y][x]["S"] and y < self._height-1:
                    if not self.axe_42(x, y) and not self.axe_42(x, y + 1):
                        intact_walls.append((x, y, x, y + 1))
        random.shuffle(intact_walls)

        for x, y, nx, ny in intact_walls[:self._wall_break]:
            if not self.axe_42(nx, ny) and not self.axe_42(x, y):
                break_wall(self._full_grid, x, y, nx, ny)

        return self._full_grid
