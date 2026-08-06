from typing import Generator

color = {
    "aqua_green": 0xFF12E193,
    "blue": 0xFF0000FF,
    "blood_red": 0xFF880808,
    "purple": 0xFF800080,
    "black": 0xFF000000,
    "br_10": 0xFFFF0000,
    "transparent": 0x00000000,
    "ocean_blue": 0xFF0066CC,
}

grid_color = {
    "navy": 0xFF003366,
    "ocean_blue": 0xFF0066CC,
    "teal": 0xFF008080,
    "steel_blue": 0xFF4682B4,
    "deep_blue": 0xFF000080,
    "blue": 0xFF0000FF,
}

color_42 = {
    "rg_1": 0xFFCC3800,
    "rg_3": 0xFFB35500,
    "rg_5": 0xFF808000,
    "rg_8": 0xFF33C700,
    "rg_10": 0xFF00FF00,

    "gb_2": 0xFF00C733,
    "gb_5": 0xFF008080,
    "gb_8": 0xFF0038CC,
    "gb_10": 0xFF0000FF,

    "br_2": 0xFF3800CC,
    "br_5": 0xFF800080,
    "br_8": 0xFFC70033,
    "br_10": 0xFF000080,
}

solve_color = {
    "green": 0xFF00FF00,
    "seafoam": 0xFF9FE2BF,
    "aqua_green": 0xFF12E193,
    "mint": 0xFF98FF98,
    "aqua_cyan": 0xFF00FFFF,
}


def generate_grid_color() -> Generator[int, None, None]:
    """Yield grid colors in a continuous loop."""
    temp = [key for key in grid_color.keys()]
    i = 0
    while True:
        if i == len(temp):
            i = 0
        take = temp[i]
        yield grid_color[take]
        i += 1


def generate_color_42() -> Generator[int, None, None]:
    """Yield 42-themed colors in a continuous loop."""
    temp = [key for key in color_42.keys()]
    i = 0
    while True:
        if i == len(temp):
            i = 0
        take = temp[i]
        yield color_42[take]
        i += 1


def generate_solve_color() -> Generator[int, None, None]:
    """Yield solve-path colors in a continuous loop."""
    temp = [key for key in solve_color.keys()]
    i = 0
    while True:
        if i == len(temp):
            i = 0
        take = temp[i]
        yield solve_color[take]
        i += 1


def generate_xy_42(width: int, height: int
                   ) -> Generator[tuple[int, int], None, None]:
    """Generate specific coordinate patterns based on grid dimensions."""
    x_42 = width // 2
    y_42 = height // 2
    list_42_i2 = [
        (x_42 - 3, y_42 - 2),
        (x_42 - 3, y_42 - 1),
        (x_42 - 3, y_42 + 0),
        (x_42 - 2, y_42 + 0),
        (x_42 - 1, y_42 + 0),
        (x_42 - 1, y_42 + 1),
        (x_42 - 1, y_42 + 2),

        (x_42 + 3, y_42 + 2),
        (x_42 + 2, y_42 + 2),
        (x_42 + 1, y_42 + 2),
        (x_42 + 1, y_42 + 1),
        (x_42 + 1, y_42 + 0),
        (x_42 + 2, y_42 + 0),
        (x_42 + 3, y_42 + 0),
        (x_42 + 3, y_42 - 1),
        (x_42 + 3, y_42 - 2),
        (x_42 + 2, y_42 - 2),
        (x_42 + 1, y_42 - 2)
    ]
    i = 0
    while True:
        if i == len(list_42_i2):
            i = 0
        yield list_42_i2[i]
        i += 1
