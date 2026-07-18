from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from string import Template

from repopilot.analysis import analyze, source_fingerprint
from repopilot.models import ProjectAnalysis

GENERATED_PATHS = (
    "AGENTS.generated.md",
    "skills/review/SKILL.md",
    "skills/release/SKILL.md",
    "commands.md",
    "analysis.json",
)


def _command_rows(analysis: ProjectAnalysis) -> str:
    rows = []
    for name, command in analysis.commands.model_dump().items():
        rows.append(f"| {name} | `{command}` |" if command else f"| {name} | Not detected |")
    return "\n".join(rows)


def _render_template(name: str, **values: object) -> str:
    template = files("repopilot.templates").joinpath(name).read_text(encoding="utf-8")
    return Template(template).substitute({key: str(value) for key, value in values.items()})


def render_agents(analysis: ProjectAnalysis) -> str:
    ecosystems = ", ".join(item.value for item in analysis.ecosystems)
    tests = ", ".join(analysis.test_frameworks) or "not confidently detected"
    return _render_template(
        "AGENTS.generated.md.tmpl",
        ecosystems=ecosystems,
        tests=tests,
        confidence=f"{analysis.confidence:.0%}",
    )


def render_skill(analysis: ProjectAnalysis, kind: str) -> str:
    if kind == "review":
        body = """1. Read the diff and identify changed public behavior.
2. Consult `analysis.json` for risky files and entrypoints.
3. Run the check and test commands from `commands.md`.
4. Report correctness, regression risk, and missing coverage with file-level evidence."""
    else:
        body = """1. Confirm the worktree is clean and tests pass.
2. Run the build command from `commands.md`.
3. Inspect the produced artifact; do not publish when confidence is low.
4. Summarize included changes, testing, and known limitations."""
    return _render_template(
        "SKILL.md.tmpl",
        kind=kind,
        title=kind.title(),
        primary_ecosystem=analysis.primary_ecosystem.value,
        body=body,
    )


def render_commands(analysis: ProjectAnalysis) -> str:
    return _render_template(
        "commands.md.tmpl",
        confidence=f"{analysis.confidence:.0%}",
        rows=_command_rows(analysis),
    )


def generate(root: Path) -> ProjectAnalysis:
    root = root.resolve()
    analysis = analyze(root)
    content = {
        "AGENTS.generated.md": render_agents(analysis),
        "skills/review/SKILL.md": render_skill(analysis, "review"),
        "skills/release/SKILL.md": render_skill(analysis, "release"),
        "commands.md": render_commands(analysis),
        "analysis.json": json.dumps(analysis.model_dump(mode="json"), indent=2) + "\n",
    }
    for relative, text in content.items():
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8", newline="\n")
    return analysis


def doctor(root: Path) -> tuple[bool, list[str]]:
    root = root.resolve()
    issues = [
        f"Missing generated file: {path}" for path in GENERATED_PATHS if not (root / path).is_file()
    ]
    analysis_path = root / "analysis.json"
    if analysis_path.is_file():
        try:
            stored = ProjectAnalysis.model_validate_json(analysis_path.read_text(encoding="utf-8"))
            if stored.source_fingerprint != source_fingerprint(root):
                issues.append("Generated files are stale: repository inputs have changed.")
        except (OSError, ValueError) as exc:
            issues.append(f"analysis.json is invalid: {exc}")
    return not issues, issues
