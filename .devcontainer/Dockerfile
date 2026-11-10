FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# VERIFY ON FIRST BUILD: these pins are from memory. If a download 404s, check the
# project's releases page and bump the version.
ARG TIPPECANOE_REF=2.72.0
ARG PMTILES_VERSION=1.22.1

# Spatial tooling + build deps for tippecanoe.
RUN rm -f /etc/apt/sources.list.d/yarn.list \
    && apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get install -y --no-install-recommends \
    gdal-bin build-essential libsqlite3-dev zlib1g-dev git curl unzip ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# uv (Python package/project manager). Consider pinning a tag instead of :latest.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# just (task runner), via the project's official installer.
RUN curl --proto '=https' --tlsv1.2 -sSf https://just.systems/install.sh | bash -s -- --to /usr/local/bin

# tippecanoe (vector tiles; can write .pmtiles directly). Built from source.
RUN git clone --depth 1 --branch "${TIPPECANOE_REF}" https://github.com/felt/tippecanoe.git /tmp/tippecanoe \
    && make -C /tmp/tippecanoe -j"$(nproc)" \
    && make -C /tmp/tippecanoe install \
    && rm -rf /tmp/tippecanoe

# pmtiles CLI (inspect/verify archives). Optional: a failed download warns instead of breaking the build.
RUN set -eux; \
    arch="$(uname -m)"; \
    case "$arch" in x86_64) a=x86_64 ;; aarch64) a=arm64 ;; *) a="" ;; esac; \
    if [ -n "$a" ] && curl -fsSL "https://github.com/protomaps/go-pmtiles/releases/download/v${PMTILES_VERSION}/go-pmtiles_${PMTILES_VERSION}_Linux_${a}.tar.gz" -o /tmp/pmtiles.tgz; then \
    tar -xzf /tmp/pmtiles.tgz -C /usr/local/bin pmtiles && rm /tmp/pmtiles.tgz; \
    else \
    echo "WARNING: pmtiles CLI not installed (check PMTILES_VERSION / arch)"; \
    fi
