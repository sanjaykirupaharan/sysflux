"""Tests for the base SysFlux CLI."""

from typer.testing import CliRunner

from sysflux import __version__
from sysflux.cli import app

runner = CliRunner()


def test_help_displays_description_and_options() -> None:
    """`sysflux --help` exits cleanly and shows top-level usage and options."""
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "SysFlux" in result.output
    assert "--version" in result.output


def test_version_long_flag() -> None:
    """`sysflux --version` prints the package version and exits cleanly."""
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.output.strip() == f"sysflux {__version__}"


def test_version_short_flag() -> None:
    """`sysflux -V` prints the package version and exits cleanly."""
    result = runner.invoke(app, ["-V"])

    assert result.exit_code == 0
    assert result.output.strip() == f"sysflux {__version__}"


def test_no_args_shows_help() -> None:
    """Running `sysflux` with no arguments displays help text."""
    result = runner.invoke(app, [])

    assert result.exit_code in (0, 2)
    assert "Usage:" in result.output
    assert "--version" in result.output


def test_unknown_option_fails() -> None:
    """An unrecognized flag exits with a non-zero usage error."""
    result = runner.invoke(app, ["--not-a-real-option"])

    assert result.exit_code == 2

