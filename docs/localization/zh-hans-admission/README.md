# Simplified Chinese product admission — separate protected gate

The existing website-owned Simplified Chinese source is provisional text.
Its full source batch was merged without public route activation. The ordinary
website locale registry continues to classify `zh-Hans` as planned. This
directory documents the separately gated production path; it is not an
activation instruction.

## Where to edit translations

Use the [translation contribution guide](../README.md) and the
[Chinese source overview](../drafts/zh-Hans/README.md). Keep every stable
function, command, source, affirmation, and historical-reading ID. Do not edit
a generated page, runtime literal coordinates, source SHA, or immutable English
text just to make a localized label fit. Translate the whole locale including
complete canonical Core guides, sessions, shared sections, and Preparation
Learning. A rights-held item is not a translation gap to fill by invention.

Chinese interface wording is in the draft's message, Learn, and staging
display resources. Website/Audio owns the public affirmation and historical
reading source files; the App projects their exact stable IDs. Core owns the
canonical modern cue meanings and complete narration. Original English audio
edition metadata and matched timed text are separate from provisional untimed
Chinese reading text. No official Chinese recordings are asserted.

The source-only renderer scripts are checked in under
`scripts/rehearse_zh_hans_*`, the independent exact-tree verifier is
`scripts/verify_zh_hans_exact_pages.py`, and the full browser acceptance
is in `scripts/test_zh_hans_*` plus the existing French/other-language
regression test. Existing source bytes and public route content must remain
unchanged except for the narrowly authorized language-picker counterpart
controls.

## Non-deploying local source review

Use the exact four-language deployment-shaped artifact and proof, clean
pinned Core and Audio repositories, and independently generated App text pack.
Do not use a partial locale, a previously modified site checkout, personal data,
or a generated page saved by hand. On the pinned Ubuntu 24.04 environment
use Python 3.12 with lxml/PyYAML, Node 24.22.1, Acorn 8.8.1 and Chromium.
Use the dependency installation recipe in the existing Pages workflow; supply
the actual Core Python environment and the pinned Acorn module. Normal site
browser/media safety limits remain in effect; the rehearsal's browser server
blocks network requests outside the local artifact and blocks audio/video.

Example (use the exact reviewed paths from the [disabled plan](../zh-hans-pages-rehearsal.json)):

```bash
export CORE_PYTHON=/path/to/pinned/core-python
export ACORN_JS=/path/to/pinned/acorn/dist/acorn.js
bash scripts/rehearse_zh_hans_official_pages.sh \
  /path/to/exact/four-locale-site /path/to/french-proof.json \
  /path/to/clean/merged-core /path/to/clean/merged-audio \
  /path/to/fresh-private-output --review-payload \
  /path/to/verified/app-text-payload /path/to/independent/project-preparation.py
```

The driver verifies exact source trees and six pinned downstream text payload
hashes, 783 original affirmation IDs, 65 historical readings, all 59 guides,
73 public commands, 73 lifecycle scopes, all 2,556 personal reading events and
52 Preparation events. It then generates the complete 89 Chinese route pairs,
verifies all 452 Learn records, original audio/timed-text references, complete
local links/anchors and exact output fingerprint. The browser gate tests
the five-language picker, Simplified Chinese regional selection and
Traditional Chinese fallback, original regional rules, storage, portable
backup, search, Smart Play settings, installer links and original source
language. All 89 routes load at both mobile and desktop widths.
Do not put the generated candidate tree in Git. A second private run must
reproduce all file hashes; when repeating an already browser-tested
byte-identical candidate only, the explicit review-only
`ZH_SKIP_BROWSER_FOR_REPEAT=1` can avoid redundant browser work. It is forbidden
for an enabled product rollout.

The current disabled local plan pins the actual merged Audio source
`66d7ff3857fcd50f061da67096a48ba30dc2ca70`, Core source
`fe3db38788cccd617d3b7176997e98a62fcf802b`, four-language Alpha.288
rollback tree `806976c1a703d97023eb4d34ac4b1674f594b3baacf01dbe64174900d61515e6`,
and private five-language candidate tree
`7428d9a4757ca1301cab8fb3960bcf5bbd386ab4e775f75fa33153901f3ebba9`.
All 1,448 files are independently verified. The existing four languages
remain the actual rollback reference.

## Product admission is separate from source closure

The [rollout switch](../zh-hans-pages-rollout.json) stays disabled unless
maintainers explicitly approve a single complete product admission. Do not
set it true to run local browser tests. An enabled rollout is rejected unless
the complete rehearsal hash and both tree pins match, the actual App release
metadata is supplied, and the four-language French job selects its exact
same-run artifact and proof. No five-language job can fall back to a smaller,
failed, unverified artifact when enabled.

Before any future activation:

1. Require actual post-merge Core and Audio gates, existing public route
   readback and exact four-language artifact rollback proof. If a later
   installer-only refresh occurs, forward the full five-language candidate
   against that verified baseline, not a stale source snapshot.
2. Complete the matching App product admission and install the real
   released Preview and Play package(s) on approved devices. Verify exact
   source revision, tag, version/build, complete localized features,
   prior languages, playback/recording identities, accessibility and
   actual settings persistence. Confirm actual package SHA and native
   receipt SHA. A local fixture, compiler pass, source-only PR, sample demo
   or provisional projection cannot stand in for this evidence.
3. Independently review and add an installed acceptance receipt under
   `docs/localization/zh-hans-admission/` **after** the actual App release
   is immutable, avoiding a circular App source hash. The plan's
   `source.app_release` requires the actual App revision/version/build,
   SHA-256 of the installed acceptance receipt and staged payload receipt,
   and the installed acceptance path. The acceptance receipt must have
   schema 1, status `installed-artifact-verified`, locale `zh-Hans`,
   exact App revision/version/build, `production_authorized:true`,
   `passed:true` and actual `installed_packages` records. Each Preview
   and Google Play record must identify its channel, package, binary SHA-256,
   native receipt SHA-256, device, language, pass, prior-language parity,
   and original recording preservation. Nothing is added here until the
   real evidence exists. Maintainers must validate device records, not
   simply set booleans.
4. The future enabled job checks that the exact Core, Audio, and App source
   pins are reachable from their protected main branches and that the real
   App release tag resolves to the pinned revision. The driver invokes the
   same ordinary App stage producer
   `packaging/stage-regular-locale-payload.sh <revision> github-linux-deb <version> <build> <output>`
   and verifies the exact staged receipt (four localized languages, five
   English and 33 localized assets, actual merged Core and Audio provenance,
   six website-consumed Chinese content hashes). Product mode cannot use
   the private review-payload interface or skip browser acceptance.
5. Reproduce the complete exact source tree against the final verified
   baseline and actual decoded downstream payload. Update pinned tree
   proofs and installer destinations if the actual released version differs;
   repeat the browser/readback gates. Only then can a separate protected
   rollout approval enable the five-language job and choose its verified
   artifact. A failed job blocks deployment. The old four-language path
   remains selected when the gate is disabled.

### Forwarding the exact proof to a later product version

The frozen Alpha.288 baseline and five-locale candidate in the current
disabled plan are evidence for **that version only**. They are not a valid
substitute for the eventual matching Chinese Preview and Google Play release.
If the actual product release differs:

1. Verify its exact signed/public release metadata and immutable source tag,
   all installer/checksum destinations (and unaffected Apple/Play destinations).
   Update the normal four-language installer source and prove the exact
   resulting four-language artifact and corresponding hosted proof. Use the
   real same-run validated four-language artifact; do not reuse a private
   or stale Alpha.288 artifact.
2. Forward the Chinese installer article from the same exact release links.
   Re-pin the rehearsal's baseline commit, run, artifact identity, full
   tree SHA-256, file count and proof SHA-256 to the verified current
   four-language artifact. Preserve the prior Alpha.288 proof independently
   as historical rollback evidence, not as the new admission pin.
3. Stage the exact actual released App source/tag using its real version
   name and code and verify every payload hash against the current merged
   Core and Audio inputs. Add the separately reviewed actual installed
   Preview and Google Play acceptance evidence, then set the rehearsal's
   `app_release` fields from that evidence. Do not change the exact
   expected fingerprints to fit an unverified package.
4. Independently generate the complete five-language candidate against that
   new baseline. Verify the exact route/control diff, original media
   identity, all browser/runtime behavior, and repeat the build for
   deterministic parity. Pin the newly verified complete tree and counts;
   retain a rollback receipt for the actual four-language baseline.
5. Update the rollout's exact rehearsal file SHA-256 and both tree hashes
   to these newly reviewed pins. Keep all proof gates intact. Only the
   separate protected, explicitly approved activation may change
   `enabled` from false to true. Never use changed line endings or hash
   normalization as a way to bypass the exact reviewed payload digest.

Do not enable simply because all source translation tests pass. The final
release owner must confirm the complete actual user-facing App and website
delivery and exact deployed readback. No new translated audio recordings or
changes to the original recordings are part of this plan.
