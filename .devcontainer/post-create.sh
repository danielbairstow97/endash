#!/usr/bin/env bash
# Runs once after the container is created. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")/.."

# Docker creates the parents of volume mount points (~/.cache, ~/.local, ...) as root.
# Chown those parents too, not just the mount points, or tools can't write caches.
sudo chown -R "$(id -u):$(id -g)" data "$HOME/.cache" "$HOME/.local"
mkdir -p data/raw data/clean data/facts data/published

# Newer Node releases no longer bundle corepack, so install it first.
export COREPACK_ENABLE_DOWNLOAD_PROMPT=0
npm install -g corepack
corepack enable 2>/dev/null || sudo env "PATH=$PATH" corepack enable
pnpm config set store-dir "$HOME/.local/share/pnpm/store"

echo ">> Python deps"
(cd pipeline && uv sync --all-extras)

echo ">> Node deps"
pnpm install

echo ">> Playwright browser (chromium only)"
pnpm --filter @energy-dashboard/e2e exec playwright install --with-deps chromium

# Optional DuckDB CLI (the Python package is already a dependency, this is just for ad-hoc SQL).
if ! command -v duckdb >/dev/null 2>&1; then
  curl -fsSL https://install.duckdb.org | sh || echo "WARNING: DuckDB CLI install skipped"
  grep -q '.duckdb/cli/latest' "$HOME/.bashrc" 2>/dev/null || \
    echo 'export PATH="$HOME/.duckdb/cli/latest:$PATH"' >> "$HOME/.bashrc"
fi

echo ">> Done. Try: just check"
