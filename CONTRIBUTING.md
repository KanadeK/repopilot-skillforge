# Contributing

Thanks for improving RepoPilot Skillforge.

## Local workflow

```bash
bash scripts/bootstrap.sh
bash scripts/check.sh
bash scripts/test.sh
bash scripts/build.sh
```

Use `bash scripts/demo.sh` when your change affects generated output or the README screenshot.

## Adding ecosystem support

Every new ecosystem must include:

- a minimal fixture under `tests/fixtures/<ecosystem>`
- golden generated output under `tests/golden/<ecosystem>`
- unit coverage for manifest detection and command inference
- integration coverage when generated file behavior changes

Keep low-confidence behavior conservative. Empty command fields are better than plausible commands that could damage a project.

## Pull request checklist

- The relevant scripts pass locally.
- Generated files are updated when templates or detection behavior changes.
- Public docs describe user-visible behavior accurately.
- No paid API or network dependency is introduced by default.
