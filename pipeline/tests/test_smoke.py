from typer.testing import CliRunner

from energy_pipeline.cli.main import app


def test_cli_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    for command in ("fetch", "build", "publish", "validate", "run-all"):
        assert command in result.output
