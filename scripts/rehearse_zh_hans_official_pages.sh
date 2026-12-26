#!/usr/bin/env bash
# Reproduce exact, disabled zh-Hans rehearsal. Never deploy from this command.
# Local review uses the exact projected text payload; the distinct product
# path stages the pinned actual downstream App release and enforces its receipt.
set -euo pipefail
umask 077
[[ $# == 7 || $# == 8 ]] || {
  echo "Usage: $0 BASELINE PROOF CORE_REPO AUDIO_REPO WORK --review-payload PAYLOAD PREPARATION_PROJECTOR | BASELINE PROOF CORE_REPO AUDIO_REPO WORK --app APP_REPO" >&2
  exit 2
}
repo=$(cd "$(dirname "$0")/.." && pwd)
plan="$repo/docs/localization/zh-hans-pages-rehearsal.json"
rollout="$repo/docs/localization/zh-hans-pages-rollout.json"
baseline=$(realpath -e "$1"); proof=$(realpath -e "$2")
core=$(realpath -e "$3"); audio=$(realpath -e "$4")
work=$(realpath -m "$5"); mode="$6"
[[ ! -e "$work" && "$work" != "$repo" && "$work" != "$repo/"* ]]
core_python=${CORE_PYTHON:?Set exact Core Python environment}
site_python=${SITE_PYTHON:-/usr/bin/python3}
node=${NODE_BIN:-node}
acorn=${ACORN_JS:?Set pinned Acorn 8.8.1 module}
mkdir "$work"
export OCF_TEST_SITE_MOUNT=/
export PATH="$(dirname "$core_python"):$(dirname "$(command -v "$node")"):$PATH"
export OCF_LOCALE_PYTHON="$core_python"
export PYTHONDONTWRITEBYTECODE=1
report=$("$site_python" "$repo/scripts/zh_hans_pages_rollout.py" "$rollout" "$plan")
enabled=$(sed -n 's/^enabled=//p' <<<"$report")
core_rev=$(sed -n 's/^core=//p' <<<"$report")
export ZH_CORE_REVISION="$core_rev"
if [[ $mode == --app && $# == 7 ]]; then
  [[ "$enabled" == true ]] || { echo "Product stage requires separately approved rollout" >&2; exit 1; }
  app=$(realpath -e "$7")
  app_revision=$(sed -n 's/^app=//p' <<<"$report")
  version=$(sed -n 's/^app-version=//p' <<<"$report")
  build=$(sed -n 's/^app-build=//p' <<<"$report")
  [[ "$(git -C "$app" rev-parse HEAD)" == "$app_revision" && -z "$(git -C "$app" status --porcelain)" ]]
  (cd "$app"; bash packaging/stage-regular-locale-payload.sh "$app_revision" github-linux-deb "$version" "$build" "$work/payload")
  payload="$work/payload"
  projector="$app/localization/zh-hans-regular-payload/projectors/project-preparation.py"
  "$site_python" "$repo/scripts/verify_zh_hans_payload.py" "$plan" "$core" "$audio" "$payload" --app "$app" --admission-root "$repo"
elif [[ $mode == --review-payload && $# == 8 ]]; then
  [[ "$enabled" == false ]] || { echo "Review payload cannot serve an enabled product rollout" >&2; exit 1; }
  payload=$(realpath -e "$7"); projector=$(realpath -e "$8")
  "$site_python" "$repo/scripts/verify_zh_hans_payload.py" "$plan" "$core" "$audio" "$payload"
else
  echo "Invalid review/product staging mode" >&2; exit 2
fi
read -r ZH_PERSONAL_SHA256 ZH_PREP_SHA256 guide_sha morning_sha <<<"$("$site_python" - "$plan" <<'PY'
import json,sys
p=json.load(open(sys.argv[1],encoding="utf-8"))["source"]["payload"]
print(*(p[k] for k in ("assets/personal/provisional/zh-Hans.json","assets/catalog/preparation-locales-draft/zh-Hans.json","assets/catalog/function-locales-draft/zh-Hans.json","assets/practice/morning-cues-zh-Hans.json")))
PY
)"
export ZH_PERSONAL_SHA256 ZH_PREP_SHA256
cd "$repo"
"$site_python" -B scripts/rehearse_zh_hans_guide_projection.py "$baseline" "$core" "$work/guides"
"$node" scripts/rehearse_zh_hans_runtime.cjs "$baseline" "$work/runtime" "$acorn"
"$node" scripts/rehearse_zh_hans_runtime_presentation.cjs "$baseline" "$work/runtime" "$work/presentation" "$acorn"
"$node" scripts/rehearse_zh_hans_practice_ui.cjs "$baseline" "$work/runtime" "$payload/assets/catalog/function-locales-draft/zh-Hans.json" "$payload/assets/practice/morning-cues-zh-Hans.json" "$work/practice" "$guide_sha" "$morning_sha"
"$site_python" -B scripts/rehearse_zh_hans_session_transcripts.py "$work/guides" "$core" "$payload/assets/personal/provisional/zh-Hans.json" "$payload/assets/catalog/preparation-locales-draft/zh-Hans.json" "$work/transcripts" --projector "$projector" --projector-python "$core_python" --prefix /zh-hans/
"$site_python" -B scripts/rehearse_zh_hans_site.py "$baseline" "$work/transcripts" "$work/presentation" "$work/practice" "$core" "$core/docs/LISTENING_GUIDE.md" "$work/composed"
"$site_python" -B scripts/rehearse_zh_hans_routing.py "$baseline" "$work/composed/zh-hans" "$work/deployment-shaped"
"$site_python" -B scripts/verify_zh_hans_exact_pages.py "$plan" "$baseline" "$proof" "$work/deployment-shaped" | tee "$work/receipt.json"
if [[ ${ZH_SKIP_BROWSER_FOR_REPEAT:-0} == 1 ]]; then
  [[ "$enabled" == false ]] || { echo "Product stage requires browser validation" >&2; exit 1; }
else
  OCF_TEST_DYNAMIC_DIRECTORIES=1 OCF_TEST_PREPARATION_MAP=1 OCF_TEST_SMART_PREFERENCES=1 OCF_TEST_PRACTICE_BACKUP=1 OCF_TEST_ZH_HANS_INSTALLERS=1 "$node" scripts/test_zh_hans_rehearsal_routes.cjs "$work/deployment-shaped"
  OCF_TEST_ZH_HANS_ADMITTED=1 OCF_TEST_DYNAMIC_DIRECTORIES=1 OCF_TEST_PREPARATION_MAP=1 OCF_TEST_SMART_PREFERENCES=1 OCF_TEST_PRACTICE_BACKUP=1 OCF_TEST_FRENCH_INSTALLERS=1 "$node" scripts/test_fr_rehearsal_routes.cjs "$work/deployment-shaped"
  "$node" scripts/test_zh_hans_all_routes.cjs "$work/deployment-shaped"
fi
