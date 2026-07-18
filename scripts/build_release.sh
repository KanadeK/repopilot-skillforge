#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TAG="${RELEASE_TAG:-v0.1.0}"
NAME="repopilot-skillforge-${TAG}"
ARCHIVE_DIR="$ROOT_DIR/release"
ARCHIVE_PATH="$ARCHIVE_DIR/${NAME}.tar.gz"

mkdir -p "$ARCHIVE_DIR"
git -C "$ROOT_DIR" archive --format=tar.gz --prefix="$NAME/" -o "$ARCHIVE_PATH" HEAD

echo "$ARCHIVE_PATH"
