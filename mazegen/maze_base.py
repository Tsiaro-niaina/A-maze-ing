class MazeGeneratorBase:
    """
    Generates, solves, and analyzes mazes using DFS and BFS algorithms.

    The maze can be perfect (a single path between any two cells) or
    imperfect (extra wall breaks to create loops). A reserved '42' block
    is embedded at the center of every maze and is never modified.
    """
    directions = [
        (0, -1),
        (1, 0),
        (0, 1),
        (-1, 0)
    ]

    def __init__(
        self,
        width: int,
        height: int,
        perfect: bool = True,
        seed: int | None = None
    ) -> None:
        """
        Initializes the MazeGenerator with dimensions and options.
        Args:
            width (int): Number of columns in the maze. Must be between
                9 and 180 inclusive.
            height (int): Number of rows in the maze. Must be between
                7 and 180 inclusive.
            perfect (bool): If True, generates a perfect maze (no loops).
                If False, randomly breaks extra walls to create cycles.
                Defaults to True.
            seed (int | None): Seed for the random number generator.
                Pass an integer for reproducible mazes. Defaults to None.
        """
        self._width: int = 0
        self._height: int = 0
        self.seed: int | None = seed
        self.perfect: bool = perfect
        self._axe_exit: dict[str, int] = {}
        self._axe_entry: dict[str, int] = {}
        self.validate_dims(width, height)
        self._solve: list[tuple[int, int]] = []
        self._full_grid: list[list[dict[str, bool]]] = []
        self._visited: list[list[bool]] = []
        self._rings: list[list[tuple[int, int]]] = []
        self._wall_break: int = 0

    def validate_dims(self, width: int, height: int) -> None:
        """
        Validates that width and height meet maze requirements.
        Args:
            width (int): Proposed number of columns.
            height (int): Proposed number of rows.
        """
        if not isinstance(width, int) or not isinstance(height, int):
            raise ValueError(
                f"Width and height must be integers. "
                f"Received: width={type(width).__name__}, "
                f"height={type(height).__name__}.")
        elif width < 9 or height < 7:
            raise ValueError(
                f"WIDTH '{width}' or HEIGHT '{height}' too small,"
                " minimum is 9x7 to support the 42 block")
        elif width > 180 or height > 180:
            raise ValueError(
                    "WIDTH or HEIGHT too large, maximum is 180x180.")
        else:
            self._width = width
            self._height = height
            self._axe_entry.update({"x": 0, "y": 0})
            self._axe_exit.update({"x": 0, "y": 0})

    def validate_axe_xy(self, axe_entry: str, axe_exit: str) -> None:
        """
        Validates and stores entry and exit coordinates.

        Parses, bounds-checks, and ensures the entry and exit points are
        distinct, inside the grid, and not inside the reserved 42 block.
        On success, updates ``_axe_entry`` and ``_axe_exit``.

        """
        if not isinstance(axe_entry, str) or not isinstance(axe_exit, str):
            raise ValueError(
                f"Width and height must be integers. "
                f"Received: axe_entry={type(axe_entry).__name__}, "
                f"axe_exit={type(axe_exit).__name__}.")
        try:
            str_xx, str_yy = axe_exit.split(",")
            str_x, str_y = axe_entry.split(",")
            xx, yy, x, y = int(str_xx), int(str_yy), int(str_x), int(str_y)
        except (ValueError, AttributeError, IndexError, Exception):
            raise ValueError(
                f"Invalid format for '{axe_entry}' or '{axe_exit}'. "
                "Expected 'x,y' with integers (e.g. '9,7')."
            )

        if self.axe_42(x, y):
            raise ValueError(f"Entry point '{x},{y}' cannot be in axe_42.")
        if self.axe_42(xx, yy):
            raise ValueError(f"Exit point '{xx},{yy}' cannot be in axe_42.")

        if x == xx and y == yy:
            raise ValueError(
                f"Entry and exit points cannot be the same: '{x},{y}'."
            )
        if self._width == self._height == 0:
            self.validate_dims(0, 0)

        if x >= self._width or y >= self._height:
            raise ValueError(
                f"Entry '{x},{y}' is out of bounds "
                f"({self._width}x{self._height})."
            )
        if xx >= self._width or yy >= self._height:
            raise ValueError(
                f"Exit '{xx},{yy}' is out of bounds "
                f"({self._width}x{self._height})."
            )
        self._axe_entry.update({"x": x, "y": y})
        self._axe_exit.update({"x": xx, "y": yy})

    def create_grid(self) -> None:
        """
        Initializes the grid, visited map, and imperfect wall budget.

        Every cell starts fully walled (N, E, S, W all True). The visited
        map is reset to all False. The wall-break budget for imperfect mode
        is set to ``(width * height) // 50``, an empirically chosen value
        that introduces enough loops on large grids (up to 180x180) without
        creating open areas wider than 2 cells.
        """
        def create_cell() -> dict[str, bool]:
            return {
                "N": True,
                "E": True,
                "S": True,
                "W": True
            }
        self._full_grid = [
            [create_cell() for _ in range(self._width)]
            for _ in range(self._height)]
        self._visited = [
            [False]*self._width for _ in range(self._height)]
        self._wall_break = (self._width * self._height) // 50

    def axe_42(self, x: int, y: int) -> bool:
        """
        Returns True if (x, y) belongs to the reserved '42' block.

        The '42' block is a hard-coded pixel-art pattern anchored at the
        center of the grid. Cells in this block are never visited, carved,
        or used as path endpoints during generation or solving.

        """
        x_42 = self._width // 2
        y_42 = self._height // 2
        return True if \
            (x == x_42 - 3 and y == y_42 - 2) or \
            (x == x_42 - 3 and y == y_42 - 1) or \
            (x == x_42 - 3 and y == y_42 + 0) or \
            (x == x_42 - 2 and y == y_42 + 0) or \
            (x == x_42 - 1 and y == y_42 + 0) or \
            (x == x_42 - 1 and y == y_42 + 1) or \
            (x == x_42 - 1 and y == y_42 + 2) or \
            (x == x_42 + 1 and y == y_42 - 2) or \
            (x == x_42 + 2 and y == y_42 - 2) or \
            (x == x_42 + 3 and y == y_42 - 2) or \
            (x == x_42 + 3 and y == y_42 - 1) or \
            (x == x_42 + 3 and y == y_42 + 0) or \
            (x == x_42 + 2 and y == y_42 + 0) or \
            (x == x_42 + 1 and y == y_42 + 0) or \
            (x == x_42 + 1 and y == y_42 + 1) or \
            (x == x_42 + 1 and y == y_42 + 2) or \
            (x == x_42 + 2 and y == y_42 + 2) or \
            (x == x_42 + 3 and y == y_42 + 2) else False
