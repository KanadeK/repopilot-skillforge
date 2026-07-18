# Detected commands

Detection confidence: **95%**. Validate commands before using them in production.

| Task | Command |
| --- | --- |
| setup | `cargo fetch` |
| test | `cargo test` |
| check | `cargo fmt --check && cargo clippy --all-targets -- -D warnings` |
| build | `cargo build --release` |
| release | `cargo publish --dry-run` |
