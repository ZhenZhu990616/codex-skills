#!/usr/bin/env bash

set -euo pipefail

SOURCE_DIR="${1:-$HOME/.codex/skills}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="$REPO_ROOT/skills"

mkdir -p "$TARGET_DIR"

shopt -s nullglob

for dir in "$SOURCE_DIR"/*; do
  [[ -d "$dir" ]] || continue

  name="$(basename "$dir")"
  mkdir -p "$TARGET_DIR/$name"

  rsync -a --delete \
    --exclude='.git' \
    --exclude='.runtime' \
    --exclude='__pycache__' \
    --exclude='.DS_Store' \
    "$dir/" "$TARGET_DIR/$name/"
done
