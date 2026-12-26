# French private source rehearsal

This is a provisional text/UI rehearsal, not a Pages deployment or a recording
release. It must not be used to replace the production exact-tree admission.
French recordings do not exist in this candidate: original recordings retain
their original language, timing, links, and asset identities.

The checked-in tools compose private copies from a verified site snapshot and
independent, revision-pinned Core/App text projections. Never use personal
recordings, private affirmations, or an active site checkout as output. Use a
fresh disposable directory. The default mount is the existing staging prefix;
for the root site set `OCF_TEST_SITE_MOUNT=/`. Dependencies are Python 3.12,
lxml, Node, Acorn, Playwright and a local Chromium executable. The browser
test blocks external hosts/requests and audio/video requests; it tests text,
settings, storage and route behavior, not audio playback.

1. `rehearse_fr_guide_projection.py` checks all 59 guides, 73 public commands,
   lifecycle scopes and 175 original recording cards.
2. `rehearse_fr_session_transcripts.py` consumes the independently generated
   French personal pack and Preparation projection, checking ordered cue and
   script identities (2,556 events, 235 keys and 52 Preparation events).
3. `rehearse_fr_runtime.cjs` and
   `rehearse_fr_runtime_presentation.cjs` translate classified display text,
   preserving non-display JavaScript structure, original settings keys and
   recording references.
4. `rehearse_fr_practice_ui.cjs` checks original historical cues, affirmation
   IDs, French guide titles and modern Morning commands without rewriting
   original history or the canonical affirmation model.
5. `rehearse_fr_site.py` and `rehearse_fr_routing.py` compose 89 route pairs
   and validate that existing localized pages differ only at the route picker.
6. Root-only `rehearse_fr_preparation_sections.py` optionally extends the
   existing pinned Preparation section mapping with the French script anchor.
   Its input must contain the exact two text source blobs specified in the
   disabled Preparation section rehearsal plan; it modifies only the four
   Preparation route controls and adds the unchanged pinned route runtime.
7. `test_fr_rehearsal_routes.cjs` verifies regional selection, explicit and
   manual choice, original audio metadata, localized guide and Preparation
   texts, Morning persistence and the affirmation inventory. Set
   `OCF_TEST_PREPARATION_MAP=1` after step 6 to test equivalent transcript
   anchors and English Listen fallback. Set `OCF_TEST_SMART_PREFERENCES=1`
   to enable the isolated local service worker and verify Smart Play defaults
   persist unchanged across French and English. Set
   `OCF_TEST_DYNAMIC_DIRECTORIES=1` to test actual search and dynamic labels in
   Browse, Downloads, Quick Reference, Learn, and Function Chains; set
   `OCF_TEST_PRACTICE_BACKUP=1` to verify the 783 public affirmation IDs,
   favorites, portable Morning snapshots, malformed backup rejection and
   actual French-to-English backup restoration.
   Set `OCF_TEST_FRENCH_INSTALLERS=1` for the exact proposed four-language
   installer/checksum destinations, unchanged prior Apple/Play links and
   mobile/desktop language-picker journeys. No installer is downloaded.
8. `docs/localization/fr-pages-rehearsal.json` pins the disabled private
   admission to the exact previously deployed practice artifact and three-language
   installer rollback proof, the proposed independently reconstructed native-apps
   overlay, revision-pinned Core and App text, 89 French route pairs, and expected
   candidate fingerprint. This permits a single coordinated installer/French
   deployment rather than a premature three-language installer update.
   `rehearse_fr_official_pages.sh` regenerates the text, publishes nothing, and
   invokes `verify_fr_exact_pages.py` to reconstruct every existing route's
   approved language-control changes and reject any other modification,
   deletion, missing translation route, or output-fingerprint drift. The
   verification discards the private route receipt from the deployment-shaped
   directory. A dedicated read-only CI workflow repeats this rehearsal and
   uploads only its proof, not the candidate site.
9. A separate `docs/localization/fr-pages-rollout.json` remains disabled until
   a maintainer approves the exact production activation. The normal Pages
   job requires both pinned Core and App revisions reachable from protected
   main, the exact verified installer-overlay tree, the pinned non-deploying
   proof, and the full interactive rerun before selecting a French Pages
   artifact. The existing base producer stays on the verified Ubuntu 26.04
   environment. The enabled French projection runs on Ubuntu 24.04, consuming
   only the exact native-apps Pages artifact and proof IDs from that same
   successful workflow run; it independently checks the pins and candidate
   fingerprint. A failed French job cannot fall back to another artifact.
   Never activate by changing the private rehearsal flag or by
   editing generated pages. When installer links or source pins change, first
   regenerate and independently pin the resulting full tree, including the
   French installer page, then update the rollout receipt. Any unexpected
   baseline change blocks replacement of the existing live site.

The existing full site validation, independently pinned deployment artifact,
full accessibility and playback acceptance, and explicit production release
gates remain necessary. No workflow or public route activation is performed
by these scripts.
