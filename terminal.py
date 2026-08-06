from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import time


def display_config(
        area_dims: dict[str, int] = {},
        axe_entry: dict[str, int] = {},
        axe_exit: dict[str, int] = {}) -> None:
    console = Console()
    with console.status("[bold green] Loading...", spinner="dots12"):
        time.sleep(0.5)
    console.log("[bold green]✔ Maze generated successfully![/]")
    tab = Table(title="", style="yellow")
    tab.add_column(
        "[cyan]                        A_MAZE_ING[/cyan]",
        style="bold",
        justify="left"
    )
    tab.add_row("[bold green]0:[/] Color animation on 42")
    tab.add_row("[bold green]1:[/] Re_generate a new maze")
    tab.add_row("[bold green]2:[/] Show/Hide path from entry to exit")
    tab.add_row(
        "[bold green]3:[/] Recolor the maze"
    )
    tab.add_row("[bold green]4:[/] Auto-play")
    tab.add_row("[bold green]5:[/] Solve")
    tab.add_row(
        "[bold green]← → ↑ ↓:[/] Move the player"
    )
    tab.add_row("[bold red]q: Quit[/]")
    tab.add_row(
        f"[dim]width:[/] [green]{area_dims['WIDTH']}[/]"
        f"       [dim]height:[/] [green]{area_dims['HEIGHT']}[/]"
        f"       [dim]entry:[/] [yellow]{axe_entry['x']},{axe_entry['y']}[/]"
        f"       [dim]exit:[/] [yellow]{axe_exit['x']},{axe_exit['y']}[/]"
    )
    panel = Panel(
        tab, expand=False, border_style="blue",
        title="[bold green]>>>> success <<<<[/]"
    )
    console.print(panel)


def error_print(error: str) -> None:
    """Print error on standard output"""
    console = Console(stderr=True)
    with console.status("[bold green] Loading...", spinner="dots12"):
        time.sleep(0.4)
    panel = Panel(
        f"[bold purple]{error}", expand=False, border_style="purple",
        title="[bold red]>>>> Failure <<<<[/]"
    )
    console.print(panel)


def error_print2(error: str) -> None:
    """Print error on standard output"""
    console = Console(stderr=True)
    with console.status("[bold green] Loading...", spinner="dots12"):
        time.sleep(0.4)
    panel = Panel(
        f"[bold yellow]{error}", expand=False, border_style="purple",
        title="[bold red]>>>> Failure <<<<[/]"
    )
    console.print(panel)
