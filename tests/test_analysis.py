from pathlib import Path

import pytest

from repopilot.analysis import analyze, detect_ecosystems, infer_commands, rank_risky_files
from repopilot.generator import render_commands
from repopilot.models import Ecosystem

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize(
    ("fixture", "ecosystem", "manifest"),
    [
        ("python", Ecosystem.PYTHON, "pyproject.toml"),
        ("node", Ecosystem.NODE, "package.json"),
        ("rust", Ecosystem.RUST, "Cargo.toml"),
    ],
)
def test_manifest_detection(fixture: str, ecosystem: Ecosystem, manifest: str) -> None:
    ecosystems, manifests = detect_ecosystems(FIXTURES / fixture)
    assert ecosystems == [ecosystem]
    assert manifests == [manifest]


def test_command_inference_for_node() -> None:
    root = FIXTURES / "node"
    commands = infer_commands(root, [Ecosystem.NODE], [])
    assert commands.test == "npm test"
    assert commands.check == "npm run lint"
    assert commands.build == "npm run build"
    assert commands.release is None


@pytest.mark.parametrize("fixture", ["python", "node", "rust"])
def test_command_output_matches_golden(fixture: str) -> None:
    actual = render_commands(analyze(FIXTURES / fixture))
    expected = (Path(__file__).parent / "golden" / fixture / "commands.md").read_text(
        encoding="utf-8"
    )
    assert actual == expected


def test_risk_ranking_prefers_auth_files() -> None:
    risky = rank_risky_files(FIXTURES / "python")
    assert risky[0].path.endswith("auth_service.py")
    assert risky[0].score >= 5


def test_analysis_has_safe_unknown_fallback(tmp_path: Path) -> None:
    result = analyze(tmp_path)
    assert result.primary_ecosystem is Ecosystem.UNKNOWN
    assert result.confidence < 0.5
    assert result.warnings
