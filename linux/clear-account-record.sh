#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# Safe default on launch: inspect only. Pass clear/restore and --apply explicitly.
exec python3 "$here/windscribe_record.py" "$@"
