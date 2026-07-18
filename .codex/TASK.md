# Build RepoPilot Skillforge

## Product

A CLI that scans a local repository and generates:

1. `AGENTS.generated.md`
2. `skills/review/SKILL.md` and `skills/release/SKILL.md`
3. `commands.md` with detected setup, test, build, and release commands
4. `analysis.json` with detected ecosystem, test framework, likely entrypoints, and risky files
5. a `doctor` command that checks whether generated files are stale

## Required CLI

- `repopilot scan <path>`
- `repopilot generate <path>`
- `repopilot doctor <path>`

## Technical Requirements

- Python 3.12
- Typer CLI
- Pydantic models
- pytest
- template-based generation
- Node, Python, and Rust manifest support for the MVP
- safe fallbacks when parsing confidence is low
- fixtures for each ecosystem

## Repository Requirements

- clean architecture under `src/`
- reproducible demo against a fixture repository
- `scripts/build_release.sh` creates `release/repopilot-skillforge-${RELEASE_TAG:-v0.1.0}.tar.gz`
- `scripts/demo.sh` runs the CLI on a fixture and generates `media/demo.png`
- README includes problem, why now, quickstart, screenshots, architecture, roadmap, and FAQ
- CONTRIBUTING requires a fixture and golden output for new ecosystem support
- CI runs bootstrap, check, test, and build on pull requests and pushes
- issue templates cover bug reports and feature requests

## Testing

- unit tests for manifest detection
- unit tests for ranking and command inference
- integration test for `repopilot generate`

## Quality Bar

- no stubbed commands
- no placeholder guidance in user-facing docs
- all tests passing
