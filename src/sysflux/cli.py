"""Command-line interface for SysFlux."""

from typing import Annotated

import typer

from sysflux import __version__

app = typer.Typer(
    name="sysflux",
    help=(
        "SysFlux — Linux-first network diagnostics toolkit.\n\n"
        "Planned v0.1.0 commands (not yet implemented): info, routes, subnet."
    ),
    no_args_is_help=True,
    add_completion=False,
)


def _version_callback(show_version: bool) -> None:
    """Print the installed package version and exit."""
    if show_version:
        typer.echo(f"sysflux {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-V",
            callback=_version_callback,
            is_eager=True,
            help="Show the installed SysFlux version and exit.",
        ),
    ] = False,
) -> None:
    """Entry callback for top-level SysFlux options."""

