#!/usr/bin/env bash
# PostToolUse hook: after Claude edits or writes a Python file, run the tests.
# If they fail, exit 2 so Claude sees the failure and has to deal with it.
set -u

input=$(cat)
file_path=$(printf '%s' "$input" | python3 -c 'import json, sys; print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))')

# Only Python files can break the tests.
case "$file_path" in
  *.py) ;;
  *) exit 0 ;;
esac

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
if ! output=$(uv run pytest -q -x 2>&1); then
  echo "Tests fail after editing $file_path:" >&2
  printf '%s\n' "$output" | tail -n 30 >&2
  exit 2
fi
exit 0
