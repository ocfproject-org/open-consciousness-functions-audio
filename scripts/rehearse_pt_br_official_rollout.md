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

The root-path browser checks are reproducible with:

```sh
node scripts/test_pt_br_official_routes.cjs NEW_LOCAL_OUTPUT
node scripts/test_pt_br_official_smart_play.cjs BASELINE NEW_LOCAL_OUTPUT
```

Run them in an environment with Playwright Core and Chrome available. Both
use a disposable profile and serve the candidate only on loopback. The
Smart Play test identifies the root-scoped official worker, checks persisted
settings in Portuguese and English, and verifies an actual edited FLAC
partial response and playback.

## Exact reference replay

- Compact baseline: Audio Actions run `50732687112` attempt 2,
  `github-pages-with-locales`, source `8cda68f9a5d17991aa658d647af8e6454d7ef3cb`.
  Tree digest: `c04753db30dd185aee25d08bc4b95ddc245bce28d036c7c9d0286f6406d91c5a`.
- Staging source: `53f07e8677aad501f27bfe376b5fabb77532bd4b` (staging #38).
  Materialize the stage artifact with `git archive COMMIT | tar -x -C NEW_STAGE`.
  Use the complete archive, including its tracked auxiliary files; do not
  substitute a filtered Pages upload or a working tree with Git metadata.
  Tree digest: `dd07234228c77dca0aee84965533f44485cf208181261d76a35faf90a529199c`.
- Rehearsal tree digest: `60766722530750085622ae75df4da890a0a2cc3bac6e13eb5213f9d8fc6ddb14`.
  Verified 90 noindex pages, 60 transcripts, six viewport widths, byte-exact
  Spanish Stereo Check and four app-facing files, and real edited FLAC
  range/playback using the already-installed production worker identity.
  No production deployment was performed.

## Guarded Pages integration

`.github/workflows/pt-br-pages-rehearsal.yml` has no deployment job or
write permissions. It retrieves the exact compact baseline, independently
rebuilds the archive from the pinned stage commit, replays both production-root
browser checks, and retains only the proof. It can run while Portuguese stays off.

The existing Pages workflow remains the sole production deployer. An explicitly
reviewed change to `enabled` in `docs/localization/pt-br-pages-rollout.json`
is required to consider Portuguese. Even then, its freshly rebuilt Spanish
baseline, full staging tree, and final candidate must match the exact reviewed
tree digests. Both Portuguese browser checks must pass before selecting the
separate artifact. Disabling Portuguese selects the normal compact EN/ES
artifact; the Spanish configuration is unchanged. New baseline/staging content
requires readmission, not an automatic digest rewrite.
