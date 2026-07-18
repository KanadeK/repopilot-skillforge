# Project Rules For Codex

- Build a polished MVP, not a toy.
- Prefer Python 3.12, uv, Typer, Pydantic, and pytest.
- Keep scripts idempotent:
  - `scripts/bootstrap.sh`
  - `scripts/check.sh`
  - `scripts/test.sh`
  - `scripts/build.sh`
  - `scripts/demo.sh`
  - `scripts/build_release.sh`
- Maintain README, CONTRIBUTING, LICENSE, CI, and issue templates with user-facing accuracy.
- Do not introduce paid APIs by default.
- Keep `media/demo.png` reproducible through `scripts/demo.sh`.
