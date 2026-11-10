set shell := ["bash", "-euo", "pipefail", "-c"]

# Published folder the harness/e2e serve until the pipeline can generate one.
fixture_published := justfile_directory() / "fixtures/contract_examples/published"

default:
    @just --list

# ── setup ────────────────────────────────────────────────────────────────
setup: pipeline-sync widget-install

pipeline-sync:
    cd pipeline && uv sync --all-extras

widget-install:
    pnpm install

# ── quality gates (the fast inner loop) ──────────────────────────────────
check: lint typecheck test contracts-test

lint:
    cd pipeline && uv run ruff check . ../tests
    cd pipeline && uv run ruff format --check . ../tests
    pnpm exec prettier --check contracts fixtures harness widget tests/e2e

fmt:
    cd pipeline && uv run ruff check --fix . ../tests
    cd pipeline && uv run ruff format . ../tests
    pnpm exec prettier --write contracts fixtures harness widget tests/e2e

typecheck:
    cd pipeline && uv run mypy src
    pnpm --filter @energy-dashboard/widget typecheck

test: test-pipeline test-widget

test-pipeline:
    cd pipeline && uv run pytest tests

test-widget:
    pnpm --filter @energy-dashboard/widget test

# Validates example artifacts against contracts/*.schema.json (+ cross-field rules).
contracts-test:
    cd pipeline && uv run pytest ../tests/integration/test_contracts.py

# Regenerate TypeScript types for the widget from the JSON Schemas.
contracts-types:
    pnpm --filter @energy-dashboard/widget gen:types

# ── pipeline (stubs for now) ─────────────────────────────────────────────
# usage: just pipeline fetch --dataset solar
pipeline *args:
    cd pipeline && uv run edp {{ args }}

# ── widget / harness ─────────────────────────────────────────────────────
widget-dev:
    pnpm --filter @energy-dashboard/widget dev

widget-build:
    pnpm --filter @energy-dashboard/widget build

# Serve harness pages + widget bundle + published data on http://localhost:8080
# usage: just serve            (fixtures)
#        just serve data/published
serve published=fixture_published: widget-build
    PUBLISHED_DIR="{{ published }}" python3 harness/serve.py --port 8080

# ── end to end ───────────────────────────────────────────────────────────
# TODO: once the pipeline works, make this depend on a `pipeline-fixtures` recipe
# and point PUBLISHED_DIR at its temp output instead of the static examples.
e2e: widget-build
    PUBLISHED_DIR="{{ fixture_published }}" pnpm --filter @energy-dashboard/e2e test

clean:
    rm -rf widget/dist tests/e2e/test-results tests/e2e/playwright-report
