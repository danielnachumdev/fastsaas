#!/usr/bin/env bash
# Stamp fastsaas.__version__ from the release tag and build the wheel.
# semver-cd contract: prints `wheel=<path>` on stdout (a no-op echo breaks
# every bumpPatch release).
set -euo pipefail

TAG="${1:?usage: build_release_wheel.sh <vX.Y.Z> <out-dir>}"
OUT="${2:?usage: build_release_wheel.sh <vX.Y.Z> <out-dir>}"
VERSION="${TAG#v}"

if [[ ! "${VERSION}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "FAIL: refused non-semver version from tag ${TAG}" >&2
  exit 1
fi

cd "$(dirname "$0")/../../python"
sed -i "s/^__version__ = .*/__version__ = \"${VERSION}\"/" src/fastsaas/__init__.py

mkdir -p "${OUT}"
if command -v uv >/dev/null 2>&1; then
  uv build --out-dir "${OUT}"
else
  python3 -m pip install --quiet build
  python3 -m build --outdir "${OUT}"
fi

WHEEL="$(ls -t "${OUT}"/*.whl | head -1)"
echo "wheel=${WHEEL}"
