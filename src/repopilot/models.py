from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class Ecosystem(StrEnum):
    PYTHON = "python"
    NODE = "node"
    RUST = "rust"
    UNKNOWN = "unknown"


class CommandSet(BaseModel):
    setup: str | None = None
    test: str | None = None
    check: str | None = None
    build: str | None = None
    release: str | None = None


class RankedFile(BaseModel):
    path: str
    score: int = Field(ge=0)
    reasons: list[str] = Field(default_factory=list)


class ProjectAnalysis(BaseModel):
    schema_version: int = 1
    root: str
    ecosystems: list[Ecosystem] = Field(default_factory=list)
    primary_ecosystem: Ecosystem
    manifests: list[str] = Field(default_factory=list)
    test_frameworks: list[str] = Field(default_factory=list)
    likely_entrypoints: list[str] = Field(default_factory=list)
    risky_files: list[RankedFile] = Field(default_factory=list)
    commands: CommandSet = Field(default_factory=CommandSet)
    confidence: float = Field(ge=0, le=1)
    warnings: list[str] = Field(default_factory=list)
    source_fingerprint: str

    @classmethod
    def unknown(cls, root: Path, fingerprint: str) -> ProjectAnalysis:
        return cls(
            root=str(root.resolve()),
            ecosystems=[Ecosystem.UNKNOWN],
            primary_ecosystem=Ecosystem.UNKNOWN,
            manifests=[],
            test_frameworks=[],
            likely_entrypoints=[],
            risky_files=[],
            commands=CommandSet(),
            confidence=0.2,
            warnings=["No supported manifest was found; generated guidance uses safe fallbacks."],
            source_fingerprint=fingerprint,
        )
