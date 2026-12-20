#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
public=$(realpath -- "${1:?Provide a generated public-site directory}")
scratch=$(mktemp -d "${RUNNER_TEMP:-/tmp}/ocf-private-affirmation.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
"${OCF_PREVIEW_PYTHON:-python3}" scripts/preview_pt_br_install.py --output "$scratch/site" --include-affirmations-from "$public"
for path in affirmations my-morning assets; do
    test ! -e "$scratch/site/$path"
    ln -s -- "$public/$path" "$scratch/site/$path"
done
OCF_PRIVATE_PREVIEW_SITE="$scratch/site" npx --no-install playwright test --config playwright.private-preview.config.js
