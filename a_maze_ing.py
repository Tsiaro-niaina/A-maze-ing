import sys
from typing import cast
import importlib
try:
    spec5 = ""
    spec5 = cast(str, importlib.import_module("rich"))
    spec3 = importlib.import_module("mazegen")
    spec4 = importlib.import_module("mlx")
except Exception as erro:
    print(f"[ERROR] Import error:{erro}", file=sys.stderr)
    if spec5 != "":
        import terminal
        error = f"[ERROR] Import error:{erro}"
        terminal.error_print(error)
    sys.exit()
from mlx_render import display_maze
from mazegen import MazeGenerator
from terminal import display_config, error_print, error_print2
sys.setrecursionlimit(100000)


def config_parsing(file_name: str
                   ) -> dict[str, int | dict[str, int] | str | None]:
    """
    Parses a maze configuration file into a settings dictionary.
    Reads a key=value text file and extracts the seven required fields.
    Lines starting with ``#`` and blank lines are ignored. Duplicate keys
    and unknown keys are reported to stderr and skipped; malformed lines
    (no ``=`` separator) are also reported and skipped. Raises on missing
    required keys, invalid value types, or if the file cannot be opened.
    """
    config: dict[str, int | dict[str, int] | str | None] = {}
    required_key = {
        "WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT", "SEED"}
    check_key = required_key.copy()
    try:
        with open(file_name, "r") as file:
            for num, line in enumerate(file, 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    try:
                        raise ValueError(
                            f"Line number {num} invalid. '{line}' ingnored")
                    except ValueError as er:
                        error = f"[ERROR] Error Parsing: {er}"
                        error_print2(error)
                        continue

                key, value = line.split("=", 1)
                key, value = key.strip(), value.strip()

                if key in required_key:
                    if key in check_key:
                        check_key.remove(key)
                    else:
                        try:
                            raise Exception(
                                f"Duplicate key detected: '{key}' ingnored")
                        except Exception as er:
                            error = f"[ERROR] Error Parsing: {er}"
                            error_print2(error)
                if key == "WIDTH":
                    try:
                        config["WIDTH"] = int(value)
                    except Exception:
                        raise ValueError(f"Invalid value for {key}: '{value}'"
                                         " is not a valid integer.")

                elif key == "HEIGHT":
                    try:
                        config["HEIGHT"] = int(value)
                    except Exception:
                        raise ValueError(f"Invalid value for {key}: '{value}'"
                                         " is not a valid integer.")

                elif key == "ENTRY":
                    try:
                        x_str, y_str = value.split(",")
                        x, y = int(x_str), int(y_str)
                        axe = {"x": x, "y": y}
                        config["ENTRY"] = axe
                    except Exception:
                        raise ValueError(
                           f"Invalid value for {key}: '{value}' "
                           "expected format 'x,y' with integers (e.g. '3,5').")

                elif key == "EXIT":
                    try:
                        x_str, y_str = value.split(",")
                        x, y = int(x_str), int(y_str)
                        axe = {"x": x, "y": y}
                        config["EXIT"] = axe
                    except Exception:
                        raise ValueError(
                           f"Invalid value for {key}: '{value}' "
                           "expected format 'x,y' with integers (e.g. '3,5').")

                elif key == "PERFECT":
                    if value == "True" or value == "False":
                        config["PERFECT"] = True if value == "True" else False
                    else:
                        raise ValueError(
                            f"Invalid value for {key}: '{value}' "
                            "did you mean True or False")
                elif key == "OUTPUT_FILE":
                    try:
                        open(value, 'w')
                        config["OUTPUT_FILE"] = value
                    except Exception:
                        raise ValueError(f"Invalid value for {key}: '{value}'"
                                         " cannot be opened for writing.")
                elif key == "SEED":
                    try:
                        config["SEED"] = int(value)
                    except ValueError:
                        config["SEED"] = None
                        if value:
                            raise ValueError(f"Error: '{value}'"
                                             "is not a valid integer.")
                else:
                    try:
                        raise Exception(f"Error Key invalide '{key}' ingnored")
                    except Exception as er:
                        error = f"[ERROR] Error Parsing: {er}"
                        error_print2(error)

    except FileNotFoundError:
        raise Exception(f"Error Parsing: File {file_name} not found")
    missing = required_key - config.keys()
    if missing:
        raise Exception(f"Missed key : {missing}")
    return config


def generate_maze() -> MazeGenerator:
    """
    Builds and solves a maze from the config file passed as argv[1].
    Parses the configuration file, validates dimensions, instantiates a
    ``MazeGenerator``, runs generation, solving, BFS wave computation, and
    writes the result to the output file defined in the config.
    """
    try:
        axe_entry: dict[str, int] = {}
        axe_exit: dict[str, int] = {}
        area_dims: dict[str, int] = {}
        output_file: str = ""
        config: dict[str, int | dict[str, int] | str | None]
        config = config_parsing(sys.argv[1])
        width = area_dims["WIDTH"] = cast(int, config["WIDTH"])
        height = area_dims["HEIGHT"] = cast(int, config["HEIGHT"])
        axe_entry = cast(dict[str, int], config["ENTRY"])
        axe_exit = cast(dict[str, int], config["EXIT"])
        output_file = cast(str, config["OUTPUT_FILE"])
        seed = cast(int, config["SEED"])
        perfect = cast(bool, config["PERFECT"])
        if area_dims["WIDTH"] < 9 or area_dims["HEIGHT"] < 7:
            raise ValueError(
                "WIDTH or HEIGHT too small,"
                " minimum is 9x7 to support the 42 block")
        if area_dims["WIDTH"] > 180 or area_dims["HEIGHT"] > 180:
            raise ValueError(
                    "WIDTH or HEIGHT too large, maximum is 180x180.")
    except Exception as er:
        raise Exception(f"config_parsing: {er}")
    try:
        grid = MazeGenerator(width, height, perfect, seed)
        grid.generate()
        grid.solver(
            f"{axe_entry['x']},{axe_entry['y']}",
            f"{axe_exit['x']},{axe_exit['y']}")
        grid.bfs_wave()
        grid.make_file(output_file)
    except Exception as er:
        raise Exception(f"MazeGenerator: {er}")
    display_config(area_dims, axe_entry, axe_exit)
    return grid


if __name__ == "__main__":
    try:
        if len(sys.argv) < 2:
            raise Exception(f"Usage: python {sys.argv[0]} <input_file>")
        grid = generate_maze()
        display_maze(grid, regenerate=generate_maze)
    except Exception as er:
        error = f"[ERROR] {er}"
        error_print(error)
