# Joint historical cue and Preparation rehearsal — source only

This candidate retains the nondeploying parts of Audio #128. It intentionally
does not include the proposed Pages workflow change, rollout flag, or active
publication plan. The disabled source pins are in
`docs/localization/preparation-sections-rehearsal.json` solely as inputs to the
local verification helper.

## Exact currently deployed input receipt

The Audio main run [51467507747](https://github.com/ocfproject-org/open-consciousness-functions-audio/actions/runs/51467507747)
for `1914bdba32858d2a3fc6336201fa120c5c7758a1` passed validation and the
existing Pages deployment. Its validation job 159048047337 reported these
whole normalized trees and retained artifacts:

| Input | Artifact ID | SHA-256 inventory fingerprint |
| --- | --- | --- |
| Admitted EN/ES/PT-BR practice UI | 17721415690 | e462d67cacc68a674215fb64dbb48a4a1e597384dcd6c1ec1ab5069f15e5dcb9 |
| Installer-layer root (`alpha.248-mixed`) | 17719947758 | 4438db00181aa607d06d250b3aca815f511830b326ab7c30771c09f20268a1f0 |

The existing deploy job 159059501096 used that installer-layer artifact.
Neither historical cue readings nor Preparation fragment mapping were selected
by this producer. The recorded fingerprints are from the hosted verification,
not a newly downloaded artifact; independently verify extracted bytes before
using them. Retrieve only those exact retained artifacts using authorized
read-only access, unpack the nested Pages tar safely into distinct owned
sibling directories, and compare the full inventories. Never substitute a
URL scrape or a fresh English-only build.

## Compose the two independent overlays

Use one clean staging checkout of exact Preparation commit
`9832da1de1193d178ef200ebfe96102b2486a1ad`, parent
`9f8b49b5f4956c7c29074784d00100f50dbc7719`, also containing the historical
tool object `b8e5bf6b3576f408b2ef78a32e0e9618c5ab2cfa` and its parent.
The Audio Git object store must contain historical source
`5ff8ad42432fc34e6e66a46e217310b8638b7843` with its exact historical pack and
original cue blobs. Use full Git history or fetch the exact required objects.
A disposable sibling scratch directory on the same filesystem as the
artifacts allows the existing local preparation copy routine to use hard
links safely. The combined final output uses independent ordinary copies.

```sh
plan=docs/localization/preparation-sections-rehearsal.json
python scripts/rehearse_historical_preparation.py "$plan" "$PRACTICE" "$INSTALLERS" "$STAGING" "$AUDIO_GIT" "$MEASURE" \
  --installer-receipt alpha.248-mixed --measure
python scripts/rehearse_historical_preparation.py "$plan" "$PRACTICE" "$INSTALLERS" "$STAGING" "$AUDIO_GIT" "$REPLAY" \
  --installer-receipt alpha.248-mixed \
  --historical-sha "$INDEPENDENT_HISTORICAL_SHA" \
  --preparation-sha "$INDEPENDENT_PREPARATION_SHA" \
  --combined-sha "$INDEPENDENT_COMBINED_SHA"
```

Review and record the three complete fingerprints between independent
runs; never invent an output SHA or accept one solely by editing a pin.
The tool first executes both independently scoped composers on the exact
same installer baseline, then joins only their eight disjoint paths (four
historical paths; three existing Preparation route config changes plus one
new localized-fragment runtime). It rejects unexpected paths, missing
files, overlaps, changed inputs or incorrect replay SHA. English historical
text, canonical IDs, app-facing catalog and source files, actual audio
links, transcripts, Smart Play registry/media, global shared runtime and
all other bytes remain unchanged. The only English route change is the
intentional Preparation section-routing slot to map a translated transcript
anchor to the existing English Listen anchor. This does not add English
or translated audio.

## Browser and native acceptance on the actual combined root

```sh
node scripts/test_historical_preparation_readings.cjs "$REPLAY"
# In a disposable authorized browser shell, serve the exact output:
python -m http.server 8000 --bind 127.0.0.1 --directory "$REPLAY"
# In another shell, while the loopback server is running:
STAGE_URL=http://127.0.0.1:8000/ node scripts/test_preparation_sections.cjs
node scripts/test_pt_br_official_routes.cjs "$REPLAY"
node scripts/test_pt_br_official_smart_play.cjs "$INSTALLERS" "$REPLAY"
node scripts/test_es_library_official.cjs "$REPLAY"
node scripts/test_native_apps_download_overlay.cjs "$REPLAY"
bash scripts/check_public_smart_play.sh "$REPLAY"
```

Historical acceptance exercises all 65 localized choices while keeping the
same original identity and wording in saved data, real search by English
and translated text, visible English-source provenance, ES→PT-BR→EN
language switching, synthetic personal text, and actual exported and
restored routine schema at 390/1280px. Preparation acceptance exercises
real equivalent transcript fragments ES↔PT-BR and both→EN, shared Listen
and unknown fragments, including late fragment changes. Check both
Preparation transcript scripts and the available original English
recording links at both widths. The source-only Python tests cover
inventory joins, output pins, input preservation, and rejection paths;
they are not real browser or audio proof.

The normal Pages workflow has no historical or Preparation rehearsal step
and selects only already-admitted artifacts. The ordinary source validation
workflow can run these new Python fixtures without deploying, but cannot
supply the actual combined root because it does not extract the retained
installer-layer archives. The current authorized computer is offline; the
actual local composition and browser/native tests remain pending. No
production authorization or live claim follows from this draft.

## Further practice and shared Preferences patches

Audio #94 preserves the current source-only replacement for the retired
private-preview tests of #111/#112. Its exact #42 staging composer changes
the six reviewed localized affirmation-interaction paths; the #43 shared
Preferences composer adds eight runtime paths and exact script bindings for
179 localized routes. Those patches share some HTML paths with the
historical and Preparation outputs. Do not replace entire shared pages from
an older independent artifact; replay the exact slot checks after the
combined artifact and measure/replay each incremental output independently.
The source-only #94 docs specify the actual route, localized backup,
affirmation/Morning and saved-data acceptance checks. After composing all
layers, rerun those tests and this historical/Preparation acceptance plus
the actual root Smart Play and app-facing checks. Neither the prior hosted
source checks nor any prior artifact pin establishes the final combined
artifact or admits it for production.
