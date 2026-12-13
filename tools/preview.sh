#!/usr/bin/env bash
# Serve the printable HTML cards locally.
#
# Usage:
#   ./tools/preview.sh          # serve on the first free port from 8000
#   ./tools/preview.sh 8080     # try 8080 first
#   PORT=9000 ./tools/preview.sh
#
# In VS Code Remote, forward the printed port from the Ports panel, then open
# the localhost URL in a browser.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# Refresh the HTML if the generator and its dependency are available.
if [[ -f tools/md_to_print_html.py ]]; then
  if ! python3 tools/md_to_print_html.py; then
    printf '\nwarning: could not regenerate HTML; serving existing files\n' >&2
  fi
fi

BASE_PORT="${1:-${PORT:-8000}}"

PORT="$(
  python3 - "$BASE_PORT" <<'PY'
import socket
import sys

base = int(sys.argv[1])
for port in range(base, base + 50):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("127.0.0.1", port))
        except OSError:
            continue
        print(port)
        break
else:
    raise SystemExit(f"no free port in {base}..{base + 49}")
PY
)"

printf '\nServing printable cards from:\n  %s/print\n\n' "$ROOT"
printf 'Open:\n  http://localhost:%s/\n\n' "$PORT"
printf 'VS Code Remote:\n'
printf '  If the page does not open, go to the Ports panel and forward port %s.\n' "$PORT"
printf '  Then open http://localhost:%s/ in your local browser.\n\n' "$PORT"
printf 'Press Ctrl+C to stop.\n\n'

exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT/print"
