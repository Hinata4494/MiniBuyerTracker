#!/usr/bin/env bash
# Runs the MiniBuyerTracker crawler. Designed to be invoked from cron, which
# provides a minimal environment — so we pin the working directory, use the
# venv's Python by absolute path, and log every run with timestamps.

# Resolve the repo directory from this script's location (so the crontab entry
# doesn't hardcode paths and the script stays portable if the repo moves).
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_DIR" || exit 1

# Playwright's browser cache lives under $HOME; make sure HOME is set even if
# cron's environment is unusually bare.
export HOME="${HOME:-/home/$(whoami)}"
export PATH="/usr/local/bin:/usr/bin:/bin:$PATH"

LOG_DIR="$REPO_DIR/logs"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/crawler.log"

PYTHON="$REPO_DIR/.venv/bin/python"

{
  echo "===== $(date '+%Y-%m-%d %H:%M:%S %z') starting crawl ====="
  "$PYTHON" -m crawler
  status=$?
  echo "===== $(date '+%Y-%m-%d %H:%M:%S %z') finished (exit $status) ====="
} >> "$LOG_FILE" 2>&1

exit "$status"
