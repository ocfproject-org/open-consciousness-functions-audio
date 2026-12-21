# Brazilian Portuguese official-path rehearsal (no deploy)

Use the exact existing compact English/Spanish Pages artifact, the separately
verified selectable Portuguese staging artifact, and the clean checked-out
staging source at its reviewed full commit. Do not use a fresh English-only
build in place of the existing compact baseline. This tool is not wired into
Pages. It does not change release settings or publish files.

Record the digests for independently verified artifacts with
`python3 scripts/rehearse_pt_br_official_rollout.py digest ARTIFACT`.
Preserve the reviewed digests and commit with the rollout evidence, then run:

```sh
python3 scripts/rehearse_pt_br_official_rollout.py rehearse \
  BASELINE SELECTABLE_STAGE STAGING_SOURCE NEW_LOCAL_OUTPUT \
  --stage-commit VERIFIED_STAGE_COMMIT \
  --baseline-sha256 VERIFIED_BASELINE_TREE_DIGEST \
  --stage-sha256 VERIFIED_STAGE_TREE_DIGEST
```

The output contains the unchanged baseline plus the approved Portuguese subtree
and narrowly expanded compact selectors. App-facing catalog, documentation
index, source manifest, Smart Play registry, locale runtime, and compact CSS
must match exactly. The Spanish standalone stereo route, global robots file,
and English/Spanish content are not replaced. Portuguese remains noindex and
its standalone experiment stays outside normal route matching.

Before any separate deployment decision, serve the generated output at the
root (not at the staging mount) and replay the mobile/desktop routing, theme,
links, listening and real Smart Play tests against that output. No production
candidate is approved by an isolated logic or fixture test.
