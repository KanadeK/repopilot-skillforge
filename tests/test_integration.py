from pathlib import Path
from shutil import copytree

from typer.testing import CliRunner

from repopilot.cli import app
from repopilot.generator import GENERATED_PATHS

FIXTURES = Path(__file__).parent / "fixtures"
runner = CliRunner()


def test_generate_and_doctor(tmp_path: Path) -> None:
    repository = tmp_path / "repository"
    copytree(FIXTURES / "python", repository)

    generated = runner.invoke(app, ["generate", str(repository)])
    assert generated.exit_code == 0, generated.output
    assert all((repository / relative).is_file() for relative in GENERATED_PATHS)

    healthy = runner.invoke(app, ["doctor", str(repository)])
    assert healthy.exit_code == 0, healthy.output

    (repository / "src/sample/cli.py").write_text("print('changed')\n", encoding="utf-8")
    stale = runner.invoke(app, ["doctor", str(repository)])
    assert stale.exit_code == 1
    assert "stale" in stale.output
