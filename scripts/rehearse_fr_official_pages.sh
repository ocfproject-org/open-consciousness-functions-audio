#!/usr/bin/env bash
# Compose and test the independently pinned French tree; never deploy.
set -euo pipefail
umask 077
[[ $# == 6 ]] || { echo "Usage: $0 BASELINE PROOF CORE_REPO APP_REPO PINNED_PREPARATION FRESH_WORK"; exit 2; }
repo=$(cd "$(dirname "$0")/.." && pwd)
plan="$repo/docs/localization/fr-pages-rehearsal.json"
site=$(realpath -e "$1"); proof=$(realpath -e "$2")
core_repo=$(realpath -e "$3"); app_repo=$(realpath -e "$4"); prep=$(realpath -e "$5")
work=$(realpath -m "$6")
[[ ! -e $work && $work != "$repo" && $work != "$repo/"* ]]
mkdir "$work"
site_python=${SITE_PYTHON:-/usr/bin/python3}
core_python=${CORE_PYTHON:?Set the exact Core Python environment}
node=${NODE_BIN:-node}
acorn=${ACORN_JS:?Set the path to the pinned Acorn 8.8.1 module}
report=$( "$site_python" - "$plan" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]))
assert p["enabled"] is False
s=p["source"]
print(s["core_revision"],s["app_revision"],s["stage_version"],s["stage_build"])
PY
)
read -r core_revision app_revision version build <<<"$report"
git -C "$core_repo" cat-file -e "$core_revision^{commit}"
[[ $(git -C "$app_repo" rev-parse HEAD) == "$app_revision" && -z $(git -C "$app_repo" status --porcelain) ]]
mkdir "$work/core"
git -C "$core_repo" -c core.autocrlf=false archive "$core_revision" | tar -xf - -C "$work/core"
export PATH="$(dirname "$core_python"):$(dirname "$(command -v "$node")"):$PATH"
export OCF_LOCALE_PYTHON="$core_python"
(cd "$app_repo"; bash packaging/stage-regular-locale-payload.sh "$app_revision" github-linux-deb "$version" "$build" "$work/payload")
"$site_python" - "$plan" "$work/payload" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=json.load(open(sys.argv[1]));root=Path(sys.argv[2]);s=p["source"]
receipt=json.loads((root/"assets/locale-package/receipt.json").read_bytes())
assert receipt["app_revision"]==s["app_revision"] and receipt["channel"]=="github-linux-deb"
for path,expected in s["payload"].items():
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==expected,path
print("Exact French App source projection verified.")
PY
cd "$repo"
"$site_python" scripts/rehearse_fr_guide_projection.py "$site" "$work/core" "$work/guides"
"$node" scripts/rehearse_fr_runtime.cjs "$site" "$work/runtime" "$acorn"
"$node" scripts/rehearse_fr_runtime_presentation.cjs "$site" "$work/runtime" "$work/runtime-presentation" "$acorn"
"$site_python" scripts/rehearse_fr_session_transcripts.py "$work/guides" "$work/core" \
  "$work/payload/assets/personal/provisional/fr.json" "$work/payload/assets/catalog/preparation-locales-draft/fr.json" "$work/transcripts" \
  --projector "$app_repo/localization/french-regular-payload/projectors/project-preparation.py" --projector-python "$core_python" --prefix /fr/
"$node" scripts/rehearse_fr_practice_ui.cjs "$site" "$work/runtime" \
  "$work/payload/assets/catalog/function-locales-draft/fr.json" "$work/payload/assets/practice/morning-cues-fr.json" "$work/practice"
export OCF_TEST_SITE_MOUNT=/
"$site_python" scripts/rehearse_fr_site.py "$site" "$work/transcripts" "$work/runtime-presentation" "$work/practice" "$work/core" "$work/core/docs/LISTENING_GUIDE.md" "$work/composed"
"$site_python" scripts/rehearse_fr_routing.py "$site" "$work/composed/fr" "$work/four"
"$site_python" scripts/rehearse_fr_preparation_sections.py "$work/four" "$prep" "$work/four-sections"
"$site_python" scripts/verify_fr_exact_pages.py "$plan" "$site" "$proof" "$work/four-sections" "$prep" "$work/deployment-shaped" | tee "$work/receipt.json"
OCF_TEST_DYNAMIC_DIRECTORIES=1 OCF_TEST_PREPARATION_MAP=1 OCF_TEST_SMART_PREFERENCES=1 OCF_TEST_PRACTICE_BACKUP=1 OCF_TEST_FRENCH_INSTALLERS=1 \
  "$node" scripts/test_fr_rehearsal_routes.cjs "$work/deployment-shaped"
