#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT_DIR/scripts/lib.sh"
SOURCE_DIR="$ROOT_DIR/tests/fixtures/python"
OUTPUT_DIR="$ROOT_DIR/demo-output/python"
ROOT_HOST="$(host_path "$ROOT_DIR")"
SOURCE_HOST="$(host_path "$SOURCE_DIR")"
OUTPUT_HOST="$(host_path "$OUTPUT_DIR")"
IMAGE_HOST="$(host_path "$ROOT_DIR/media/demo.png")"

"$UV_BIN" run python "$ROOT_HOST/scripts/prepare_demo.py" "$SOURCE_HOST" "$OUTPUT_HOST"
"$UV_BIN" run repopilot generate "$OUTPUT_HOST"
"$UV_BIN" run repopilot doctor "$OUTPUT_HOST"
"$UV_BIN" run python "$ROOT_HOST/scripts/render_demo.py" "$OUTPUT_HOST" "$IMAGE_HOST"

echo "Demo output: $OUTPUT_DIR"
echo "Demo image: $ROOT_DIR/media/demo.png"
