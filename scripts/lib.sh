#!/usr/bin/env bash

resolve_uv() {
  if command -v uv >/dev/null 2>&1; then
    command -v uv
    return 0
  fi

  if command -v uv.exe >/dev/null 2>&1; then
    command -v uv.exe
    return 0
  fi

  if command -v cmd.exe >/dev/null 2>&1 && command -v wslpath >/dev/null 2>&1; then
    local win_uv
    win_uv="$(cmd.exe /c where uv 2>/dev/null | tr -d '\r' | head -n 1)"
    if [ -n "$win_uv" ]; then
      wslpath "$win_uv"
      return 0
    fi
  fi

  echo "uv is required. Install it from https://docs.astral.sh/uv/." >&2
  return 127
}

UV_BIN="${UV_BIN:-$(resolve_uv)}"

host_path() {
  local input_path="$1"
  if [[ "$UV_BIN" == *.exe ]] && command -v wslpath >/dev/null 2>&1; then
    wslpath -w "$input_path"
    return 0
  fi
  printf '%s\n' "$input_path"
}
