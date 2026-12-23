# Localized practice interaction review (no deployment)

The existing reviewed staging tree includes the exact 783-line ES and PT-BR
affirmation packs, but retained several English UI strings and literal
accent-sensitive search. The source-only correction is staging [#42](https://github.com/ocfproject-org/ocf-website-staging/pull/42),
exact candidate `42228aaf19048d2cd00eea493b55b43452612d96` (parent `9f8b49b5f4956c7c29074784d00100f50dbc7719`).
No canonical English data, translation lines, stored IDs, workflow, or
publication state changes. The former private-preview tests in #94, #111,
and #112 are replaced by actual staged/official route coverage.

Use the installed project Playwright dependencies, a clean checkout of that
exact staging source, and a disposable browser:

```sh
node scripts/test_practice_ui_affirmation_interactions.cjs /path/to/stage /ocf-website-staging/
```

For production-layout review, obtain the actual latest approved complete root
artifact and its independently verified inventory fingerprint. The correction
must be composed only after all already admitted overlays, never instead of
them. Do not loosen the old practice UI plan or either historical cue or
Preparation correction. Measure once and independently replay using the exact
same baseline and source; publish nothing here.

```sh
python scripts/rehearse_practice_interactions.py /path/to/baseline /path/to/stage /path/to/new-output \
  --baseline-sha "$BASELINE" --measure
python scripts/rehearse_practice_interactions.py /path/to/baseline /path/to/stage /path/to/replay \
  --baseline-sha "$BASELINE" --output-sha "$INDEPENDENT_OUTPUT_SHA"
node scripts/test_practice_ui_affirmation_interactions.cjs /path/to/replay /
```

Pass both the existing localized practice/Morning and full root browser tests
on that composed artifact as well. This source review produces no admission
receipt or deployment authority. Its six changed paths are tightly scoped; no
other output paths, English source, or app wire inputs may change. Shared
preferences/backup runtime copy is a separate follow-up and must be kept
compatible with this behavior.
