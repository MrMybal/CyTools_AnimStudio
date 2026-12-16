#!/usr/bin/env sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
RUNTIME="$ROOT/runtime/linux/python/bin/python"
SYSTEM_PYTHON=""
for candidate in python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1; then SYSTEM_PYTHON="$candidate"; break; fi
done
if [ -x "$RUNTIME" ]; then SYSTEM_PYTHON="$RUNTIME"; fi
case "${1-}" in
    --install|--repair|--check-installation)
        action="$1"; shift
        if [ -z "$SYSTEM_PYTHON" ]; then printf '%s\n' 'Python 3.11 or 3.12 is required. See app/Docs/Linux.md.' >&2; exit 1; fi
        case "$action" in
            --repair) exec "$SYSTEM_PYTHON" "$ROOT/app/scripts/bootstrap_linux.py" --repair "$@" ;;
            --check-installation) exec "$SYSTEM_PYTHON" "$ROOT/app/scripts/bootstrap_linux.py" --check "$@" ;;
            *) exec "$SYSTEM_PYTHON" "$ROOT/app/scripts/bootstrap_linux.py" "$@" ;;
        esac
        ;;
esac
if [ ! -x "$RUNTIME" ]; then
    if [ -z "$SYSTEM_PYTHON" ]; then printf '%s\n' 'Python 3.11 or 3.12 is required. See app/Docs/Linux.md.' >&2; exit 1; fi
    "$SYSTEM_PYTHON" "$ROOT/app/scripts/bootstrap_linux.py" --gui
fi
if [ "${1-}" = '--cli' ]; then shift; exec "$RUNTIME" "$ROOT/app/tool.py" "$@"; fi
exec "$RUNTIME" "$ROOT/app/desktop.py" "$@"
