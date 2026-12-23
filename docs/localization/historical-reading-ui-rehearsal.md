# Historical My Morning: local-only admission rehearsal

This tool has no enabled flag, Pages step, remote publish action, production
manifest, or trust claim. It does not build or modify any existing Pages artifact.
It creates a new local candidate from the exact admitted EN/ES/PT practice tree
or a verified installer-only successor. Never pass this output to
Pages before the separate publication decision and exact release gates.

## Reproducible read-only inputs

- Staging tool commit b8e5bf6b3576f408b2ef78a32e0e9618c5ab2cfa,
  exact parent 9f8b49b5f4956c7c29074784d00100f50dbc7719; fetch to depth 2 so the parent
  is resolvable, or use a full Git object store. Do not use uncommitted site files.
- Historical source 5ff8ad42432fc34e6e66a46e217310b8638b7843 with exact
  draft pack 27f81235a73649e7430287ab0e4054d4399922f6 and canonical English
  cue blob fe0d99859c3e6a43e4fee85a28d7ef2e4ad2eac5.
- A disposable copy of the actual normalized Pages artifact. For the admitted
  practice UI its complete-tree fingerprint is e462d67c…. The verified #131
  production Pages artifact 17667633484 has fingerprint 186af570…. The #132
  guarded PR artifact 17669271042 has fingerprint 4438db00…. Do not present
  that guarded proof as live; independently read back actual #132 production
  run 51359154695 before any production admission. Use the full matching
  digest in the tool and independently verify artifact provenance.

Run from Audio in an authorized isolated workspace with Node and normal Python
validation dependencies installed:

```sh
python scripts/historical_reading_ui_admission.py "$PAGES" "$STAGING_GIT" "$AUDIO_GIT" "$CANDIDATE" \
  --baseline-sha "$EXPECTED_BASELINE" --measure
python scripts/historical_reading_ui_admission.py "$PAGES" "$STAGING_GIT" "$AUDIO_GIT" "$REPLAY" \
  --baseline-sha "$EXPECTED_BASELINE" --output-sha "$INDEPENDENTLY_MEASURED_SHA"
```

The first run reports old/new hashes for only the two localized My Morning
routes and their two scripts, preserving all English and app-contract bytes by
full inventory comparison. Repeat with fresh output to reproduce the exact
fingerprint. On the latest real Pages-shaped artifact, independently exercise
390/1280px Chromium and the saved-row export/import from hosted source-only
rehearsal 51303683881; that prior run does not itself admit a Pages artifact.
Before any future publication check for intervening overlays and obtain a fresh
baseline receipt. Keep the exact language selection, no remote pack requests,
original stable IDs and English text, unrelated personal cues, and theme.
