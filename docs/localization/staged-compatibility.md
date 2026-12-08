# Staged website and native-app compatibility gate

This is an internal verification record, not a release or translation approval.
The locale scaffold remains unpublished and no public paths were added.

## Compared builds

- Live baseline: `e6b8fa72af8e593e9aa19bdcdd550adadbd4f80f`.
  [Successful Pages run](https://github.com/ocfproject-org/open-consciousness-functions-audio/actions/runs/47698751623),
  deployment `8332389251`.
- Staged source: `90a1fd5b30b92bfff1604ce37985cbf3c2fcf82e`.
- Pinned core source: `22e65458a575e0a876a46f5d76b779521f758dc4`.
  Both builds used the same published catalog, verified transcript sidecars,
  pinned guide export, and SHA-pinned public Smart Play bundle.
- Both isolated generated directories passed `scripts/validate_site.py`.
  Their complete inventories matched byte-for-byte: 570 files, inventory SHA-256
  `ca8bbf92849a1b2d6197f2442bc6784165acb027f5fa7c38be755b4e36c3e3fa`,
  calculated from sorted paths with each file's SHA-256.
- The exact deployed Pages artifact was also inspected. 567 of its 570 files
  matched the local output byte-for-byte. The isolated continuous Smart Play
  Energy Ball experiment was re-encoded locally, so its hash-named MP3 and
  `stream.json` differed, as did the aggregate `site-build-receipt.json`.
  This was the same in both local builds, not a scaffold change. The production
  Smart Play registry, worker and player assets matched the deployment.

## Public contracts checked

| Surface | Staging result |
| --- | --- |
| App-facing catalogs and guide metadata | `/catalog.json`, `/browse-catalog.json`, `/documentation-index.json` and `/source.json` matched live bytes; existing English paths/status unchanged. |
| Transcript and Smart Play references | All 178 TXT and 178 VTT sidecars reverified in the builder; one of each also matched the live HTTP body. Public Smart Play registry, worker and virtual-FLAC implementation matched live. |
| Install and downloads | `/native-apps/`, `/downloads/` and `/privacy/` matched live. Browser tests checked native app instructions and links, original released formats, and no silent format fallback. This does not verify eligibility in an app store or install an APK. |
| Website backup | Real staged browser exported all three scopes and restored them into a separate clean browser context; invalid input did not write data. The synthetic file SHA-256 is `5f70bd36621edeb98580868f8de0b356346fa30fc07ce8d5527b00412d2ade70`. |
| Redirects, caches and indexing | Function Chains redirect behavior and direct listening links passed browser checks. Sitemap and robots matched live. `/es/`, `/pt-BR/` and the internal registry URL returned 404 on staging. Local HTTP is not a reproduction of GitHub Pages/CDN caching headers or TLS. |

35 focused headless Chromium tests passed. The normal public Smart Play
service-worker path also passed actual playback and seeking on desktop and mobile
browser contexts for `OCF-FND-004`, `OCF-EXP-007` and `OCF-AUT-001`, starting with
the original and explicitly selecting the edited relaxation. Separately, the
regenerated continuous experiment passed byte-range checks and playback across
the edited join in desktop and Android-emulated Chromium; switching back retained
the default FLAC choice. The staging server bound only to loopback; no public
or LAN preview was created.

## Native checks are separate

Before any website promotion, exercise **both** the currently distributed and
candidate native app against staging metadata and the actual synthetic website
backup, with clean and previously populated **test** profiles. Check browse and
guide presentation, exact MP3 and FLAC availability, original and Smart Play
behavior, external download/install paths, and backup preview/import without
losing unrelated test data. Reopening the app and deliberately importing the same
backup again should not duplicate saved test items. Check physical Android
pickers/permissions, and any desktop runtime being claimed, separately.

Use the native loopback-only test harness for staged fetching, or seed a
disposable exact-package app profile with the staged catalog and guide bytes to
exercise its offline rendering and backup import. The latter is not a live
network refresh test. Do not change the shipping production origin, add a
general HTTP option, edit DNS, install a trusted fake production certificate,
reuse personal app state, or advertise support before those checks pass.

Nothing here clears the independent native-speaker translation review or the
separate publication approval required by the contributor workflow.

## Separate search localization candidate (not in the prior preview)

Test with an English recording and a separate reviewed display title.
Both must rank as direct titles; recording language, title, cue, URL,
version, and learned identity must remain unchanged. In the disposable
fixtures, the exact accented and decomposed forms rank naturally;
unaccented atencao and concentracion find Atenção and Concentración
before a rival row mentioning the query only in its description.
Function Chains uses the same search-only folding. Spanish ñ remains
distinct from n, and combining marks of non-Latin scripts are not
discarded. Genuine typos remain a fallback, and the literal cue
PLUS FOOD LESS has its existing rank and display text.

Browse, Downloads and Chains search fixtures, generated Downloads markup
with escaping, and existing unit regressions are covered at source
level. 273 Python tests plus eight non-browser JavaScript scripts passed
on Python 3.12 and Node 24. Existing staged output and machine contracts
have not been changed. The browser guard needs a freshly generated
candidate; its source-only worktree could not serve the generated
Quick Reference route. Build a new staged output with verified baseline
media and rerun real browser and native-app compatibility before
promoting. This is not evidence of app-side localized search.

### Corrected search preview verification

A fresh generator pass against pinned core and transcript inputs caught an
issue the synthetic unit shape had hidden: guide titles are structured
records, not strings. Fixed extraction of the exact display text, and
verified equal English titles do not emit a redundant search attribute.
The English-only preview has no draft title aliases.

The loopback preview retains all 570 prior staged paths. Only the three
search scripts, 90 HTML script cache fingerprints, and the receipt changed.
Catalogs, source pin, sitemap, robots, all 178 TXT and 178 VTT transcripts,
sealed Smart Play files, and existing install/download links match the
prior stage. Payload inventory SHA-256 (excluding its receipt):
`26fb1b54b141480bbcd3a60badda41cc9f103285e84e14606db48981f2eddc7f`.
The preview uses preserved pre-existing Smart Play artifacts, not a newly
encoded experiment or a production Pages deployment.

273 Python tests and 24 headless Chromium checks passed (23 existing and
one synthetic localized title). These covered search, Chains, install
guidance, and all backup scopes. The new check kept Nutricia's English
recording title, cue text, edition and links while a neutral Spanish
accent-free, composed, or decomposed query beat a description-only rival.

Exact Linux Alpha.101 and Alpha.107 passed packaged browse, search, detail,
and disconnected playback/pause/resume/stop at 200% text with the new
preview's verified catalog and guide bytes. Alpha.107 imported the
unchanged synthetic browser backup: seven additions after review, seven
duplicates on repeat, unchanged data on repeat. These were disposable
profiles, not live HTTP refresh, physical device or store tests. No Play
or website deployment. Android exact compatibility, a tested app rollout,
and a production-path website rollback rehearsal remain open.

### Keep display aliases out of learned and routine identity

The corrected preview changes only presentation/search inputs; the
canonical learning feed and the routine comparison modules are byte
unchanged. A browser fixture saved one real synthetic learned Nutricia
record, then exercised Spanish-looking, Brazilian Portuguese-looking and
English guide search aliases. The canonical learning JSON and the saved
record key/value remained unchanged. These were injected aliases, not
activated locales or a production language-switch test. Existing staged
Chromium controls also passed for a genuinely newer audio edition and
for mixed original/OCF morning cues surviving a backup round-trip.

When approved display locales enter the actual website selector, repeat
the browser backup and locale round-trip including a genuinely changed
source-guide revision and a newer recording edition. Pass only canonical
source identity/revision to Learned. For the already equivalent OCF and
Human Plus Plus Focus choices, use the stable canonical source and cue
locale through the routine candidate key; do not merge unrelated commands
with coincidentally equal wording. Check no false update, no newly
eligible duplicate, unchanged saved records, and preserved resume and
setup behavior. Routing still requires a separate test; shared web
storage alone does not prove cross-path resume. No deployment change.

### Stable fragments for reviewed labels

The isolated generator now handles Function Chains grouping by stable
canonical fragment, not translated title. A display-only heading overlay
resolves the canonical fragment first and keeps the spoken mode, function
links, original sequence and source references separate. Generic heading
and TOC display text can likewise change without rewriting a fragment.
No reviewed overlay is wired into the public build or app-facing data.

Spanish and Brazilian Portuguese synthetic Weight management labels
retained the same 17 cards, group, step ordering, Food Less cue and
links. Two Arabic fixture labels on distinct source headings retained
distinct existing fragments and the old headphones/stereo permalink.
Unknown fragments, ambiguous canonical headings and unsafe display
text fail closed. The Python suite passed 275 tests. Browser acceptance
on a real locale route, including an existing help fragment opened
with JavaScript off, remains a promotion gate.

### Loopback-only Nutricia reader

Run the separate preview server with a verified generated site and the exact
Spanish JSON already used by the native reader:

```sh
python3 scripts/serve_private_spanish_preview.py VERIFIED_SITE NUTRICIA_ES_JSON
```

Open the printed loopback URL. The server overlays a single provisional
Spanish page in memory and writes nothing into the generated site. Stop
it with Ctrl-C. The original English guide remains available from the
reader. There is no official Spanish audio, no optional-stage text, and
no automatic language selection. The ordinary builder does not import
translations from this preview. Publication validation rejects both the
preview route and the page marker, even if the HTML is moved.

The preview uses the same exact Locked-008, 43-event payload as the app's
opt-in reader. Chromium checked the text, keyboard return to English,
and layout at desktop and mobile widths without JavaScript. The five
app-facing/index resources checked through HTTP match the staged bytes,
and the complete 570-file snapshot was unchanged before and after. The
exact Alpha.110 Linux package also passed offline playback and a staged
synthetic backup round-trip: seven new records, then seven duplicates
and no file changes on repeat. This is not fresh-network catalog or
Android handset verification. No public locale route was enabled.
