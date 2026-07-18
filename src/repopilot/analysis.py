from __future__ import annotations

import hashlib
import json
import tomllib
from pathlib import Path
from typing import Any

from repopilot.models import CommandSet, Ecosystem, ProjectAnalysis, RankedFile

MANIFESTS = {
    "pyproject.toml": Ecosystem.PYTHON,
    "package.json": Ecosystem.NODE,
    "Cargo.toml": Ecosystem.RUST,
}
IGNORED_DIRS = {".git", ".venv", "node_modules", "target", "dist", "build", "release"}
GENERATED_FILES = {
    "AGENTS.generated.md",
    "analysis.json",
    "commands.md",
    "skills/review/SKILL.md",
    "skills/release/SKILL.md",
}
RISK_TERMS = {
    "auth": 5,
    "security": 5,
    "payment": 5,
    "migration": 4,
    "deploy": 4,
    "config": 3,
    "secret": 6,
    "permission": 5,
}


def _read_toml(path: Path, warnings: list[str]) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        warnings.append(f"Could not parse {path.name}: {exc}")
        return {}


def _read_json(path: Path, warnings: list[str]) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        warnings.append(f"Could not parse {path.name}: {exc}")
        return {}


def relevant_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        relative_posix = relative.as_posix()
        if not path.is_file() or any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if relative_posix in GENERATED_FILES:
            continue
        if path.name in MANIFESTS or path.suffix in {".py", ".js", ".ts", ".rs", ".lock"}:
            files.append(path)
    return sorted(files, key=lambda item: item.as_posix())


def source_fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    for path in relevant_files(root):
        relative = path.relative_to(root).as_posix()
        digest.update(relative.encode())
        try:
            digest.update(path.read_bytes())
        except OSError:
            digest.update(b"<unreadable>")
    return digest.hexdigest()


def detect_ecosystems(root: Path) -> tuple[list[Ecosystem], list[str]]:
    found = [(name, ecosystem) for name, ecosystem in MANIFESTS.items() if (root / name).is_file()]
    return [item[1] for item in found], [item[0] for item in found]


def infer_commands(root: Path, ecosystems: list[Ecosystem], warnings: list[str]) -> CommandSet:
    if Ecosystem.PYTHON in ecosystems:
        data = _read_toml(root / "pyproject.toml", warnings)
        has_pytest = "pytest" in data.get("tool", {}) or (root / "tests").is_dir()
        return CommandSet(
            setup="uv sync --all-extras",
            test="uv run pytest" if has_pytest else None,
            check="uv run ruff check ." if "ruff" in data.get("tool", {}) else None,
            build="uv build",
            release="uv build",
        )
    if Ecosystem.NODE in ecosystems:
        data = _read_json(root / "package.json", warnings)
        scripts = data.get("scripts", {}) if isinstance(data.get("scripts"), dict) else {}
        runner = "npm"
        return CommandSet(
            setup="npm ci" if (root / "package-lock.json").exists() else "npm install",
            test=f"{runner} test" if "test" in scripts else None,
            check=f"{runner} run lint" if "lint" in scripts else None,
            build=f"{runner} run build" if "build" in scripts else None,
            release=f"{runner} publish" if not data.get("private", False) else None,
        )
    if Ecosystem.RUST in ecosystems:
        return CommandSet(
            setup="cargo fetch",
            test="cargo test",
            check="cargo fmt --check && cargo clippy --all-targets -- -D warnings",
            build="cargo build --release",
            release="cargo publish --dry-run",
        )
    return CommandSet()


def find_entrypoints(root: Path, ecosystems: list[Ecosystem], warnings: list[str]) -> list[str]:
    entries: list[str] = []
    if Ecosystem.PYTHON in ecosystems:
        data = _read_toml(root / "pyproject.toml", warnings)
        scripts = data.get("project", {}).get("scripts", {})
        if isinstance(scripts, dict):
            entries.extend(f"{name} -> {target}" for name, target in sorted(scripts.items()))
        for candidate in ("src/main.py", "main.py", "app.py"):
            if (root / candidate).is_file():
                entries.append(candidate)
    if Ecosystem.NODE in ecosystems:
        data = _read_json(root / "package.json", warnings)
        for key in ("main", "module", "bin"):
            value = data.get(key)
            if isinstance(value, str):
                entries.append(value)
            elif isinstance(value, dict):
                entries.extend(str(item) for item in value.values())
    if Ecosystem.RUST in ecosystems:
        entries.extend(path for path in ("src/main.rs", "src/lib.rs") if (root / path).is_file())
    return list(dict.fromkeys(entries))


def rank_risky_files(root: Path) -> list[RankedFile]:
    ranked: list[RankedFile] = []
    for path in relevant_files(root):
        relative = path.relative_to(root).as_posix()
        lowered = relative.lower()
        reasons: list[str] = []
        score = 0
        for term, weight in RISK_TERMS.items():
            if term in lowered:
                score += weight
                reasons.append(f"path contains '{term}'")
        try:
            line_count = len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
        except OSError:
            line_count = 0
        if line_count > 500:
            score += 3
            reasons.append("large file (>500 lines)")
        elif line_count > 200:
            score += 1
            reasons.append("large file (>200 lines)")
        if path.name in MANIFESTS:
            score += 1
            reasons.append("build manifest")
        if score:
            ranked.append(RankedFile(path=relative, score=score, reasons=reasons))
    return sorted(ranked, key=lambda item: (-item.score, item.path))[:10]


def analyze(root: Path) -> ProjectAnalysis:
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root}")
    fingerprint = source_fingerprint(root)
    ecosystems, manifests = detect_ecosystems(root)
    if not ecosystems:
        return ProjectAnalysis.unknown(root, fingerprint)
    warnings: list[str] = []
    commands = infer_commands(root, ecosystems, warnings)
    entries = find_entrypoints(root, ecosystems, warnings)
    confidence = 0.95 if not warnings else 0.65
    return ProjectAnalysis(
        root=str(root),
        ecosystems=ecosystems,
        primary_ecosystem=ecosystems[0],
        manifests=manifests,
        test_frameworks=detect_test_frameworks(root, ecosystems, warnings),
        likely_entrypoints=entries,
        risky_files=rank_risky_files(root),
        commands=commands,
        confidence=confidence,
        warnings=warnings,
        source_fingerprint=fingerprint,
    )


def detect_test_frameworks(
    root: Path, ecosystems: list[Ecosystem], warnings: list[str]
) -> list[str]:
    frameworks: list[str] = []
    if Ecosystem.PYTHON in ecosystems:
        data = _read_toml(root / "pyproject.toml", warnings)
        text = json.dumps(data)
        if "pytest" in text or (root / "tests").is_dir():
            frameworks.append("pytest")
    if Ecosystem.NODE in ecosystems:
        data = _read_json(root / "package.json", warnings)
        text = json.dumps(data)
        frameworks.extend(name for name in ("vitest", "jest", "mocha") if name in text)
    if Ecosystem.RUST in ecosystems:
        frameworks.append("cargo test")
    return frameworks
