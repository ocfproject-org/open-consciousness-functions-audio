# Spanish Learn preview (not the Spanish website)

The seven `learn-*.json` input drafts are reused verbatim from Audio
`a8baf058da642f4e06d6b5a1de239c6dd9f2b976` (the complete Spanish website draft branch at integration).
The associated English record inventory is still byte-identical to its
pinned `docs/website/knowledge-base.json` (SHA-256
`c1a5a9dfb7b56242e83cfe1e8bbd619ba10e4bbc0c283bf8f666664d57156894`).
`learn-labels.json` completes the display labels and preview guidance.

| Staged Learn route | Coverage |
| --- | ---: |
| `/learn/` | 1 landing record and all 4 canonical links |
| `/learn/glossary/` | 154 glossary IDs |
| `/learn/faq/` | 95 question IDs and 23 practical-tip IDs |
| `/learn/sources/` | 130 public source annotation IDs |
| `/learn/history/miranon/` | 50 historical IDs |

The 55 reusable interface messages are bound by semantic ID. Four
conditional messages are not emitted by the current facts: generic
alternative link, no-public-link notice, publisher reading route note,
and editorial retrieval status. The Spanish preview changes display text,
not record IDs, provenance, archive dates, original cited titles, URLs,
English search aliases, or recorded cues. The existing public-only Learn
inventory excludes held concepts; no rights-held text or audio is added.
The existing project convention is **Activa** (pronounced
`ak-TI-va`, /akˈtiβa/) for newly authored Spanish cues. Preserve quoted
English recording cues exactly, not as default Spanish commands. The
preview explains the difference and does not generate playable audio.

## Local inspection

From this repository, use a disposable directory outside the checkout:

```sh
scratch="$(mktemp -d)"
python scripts/preview_es_learn.py --output "$scratch/preview"
python -m http.server 8765 --bind 127.0.0.1 --directory "$scratch/preview"
```

Open `http://127.0.0.1:8765/`; stop the server and remove that scratch
directory after inspection. Rendering requires complete IDs and an exact
English source fingerprint. Links within Learn keep their IDs. Guides,
downloads and listening links point to the existing English site, clearly
identified in the banner. All preview scripts and styles are local. No
language chooser, analytics, locale redirects, canonical claims, locale
URLs, catalog, feeds, sitemap or audio are emitted. The Pages validator
rejects the preview directory or its marker even if copied elsewhere.

## What is still separate

This builds only the Learn area and does not change the English Pages
artifact, its app-facing feeds, or the production install/download routes.
The multi-surface Audio Spanish draft branch also contains authored
article/OS-guide and generated shell/player message drafts; those are not
production bindings here. App-projected canonical Spanish function text,
guide/transcript and edition-language handling, Smart Play controls,
backup/UI messages, public practice content and locale-wide publication
still require their own reconciled implementation. No rights-held
affirmations were imported into this preview. Do not promote five Learn
pages as a complete website locale. Runtime and deployment remain
separate from authoring.

## Onboarding and installation (private opt-in)

Add `--include-onboarding` to the preview command above. The same protected
artifact adds **Empieza aquí**, **Cómo funciona OCF**, and **Instala las
aplicaciones de OCF**, plus device audio guides for Android, iPhone/iPad,
Linux, macOS and Windows: 8 text/help routes, 13 including Learn. The 8
English article inventories stay pinned to the current source fingerprints;
recheck translations on any source change. The install guide binds the
actual verified English download/checksum/instructions URLs, version
labels, and DEB install command, not the obsolete draft links. It explains
the separate Android Preview and Play identities, backup before changing
channels, personal signing for iPhone/iPad, and the current lack of a
public macOS installer. Platform setup advice is documentation, not an
on-device test.

Navigation shares IDs with the broad Spanish shell draft. Only the static
guidance and existing Learn library are staged: links to English-only
playback, Preparation Learning, function guides and unaffiliated sites
are not intercepted. No English playback controls, learned-setting
writes, untranslated audio, or Smart Play UI are embedded. The site
home/catalog, Listening Guide's stereo and Smart Play controls, Quick
Reference/Function Chains, function details and versioned transcripts,
personal tools, social/privacy/changelog, and public language negotiation
still need their own complete route/content parity. No locale links or
canonical paths are added to the production Pages artifact.

The pinned English sitemap contains 88 public URLs, including 60 in the
function catalog namespace and six listening routes. The private preview
covers 13 corresponding static guidance/library routes (75 are not
staged); none are exposed as public Spanish URLs. The five device pages
cover all documented platforms at the text level. Dynamic shell authoring
still has 12 unbound generated-page groups; the playback and Smart Play
drafts cover seven client modules and one editor module but are not safe
to wire into production untranslated state, transcripts, and cue data.

### Interactive stereo check (private opt-in)

Use `--include-onboarding --include-stereo-check` together to add the real
left/right audio check. The preview compiles the same approved HTML and
client audio logic used by the English Listening Guide, with the complete
10 component labels and 8 runtime messages bound by stable Spanish IDs.
It uses the same short, low-level local signal, supports Stop, and remembers
that both tones completed only in the current browser origin. It does not
detect the headphones, record, fetch assets, or add or translate recordings.
Links from Start, How, and the five device guides reach the Spanish check.
This is one complete interaction, not a translated listening player or
the whole Listening Guide. Public Spanish routes, player shell, catalog
search/results, function/recording locale pairing and transcripts remain
separate.

Of 159 registry messages across the seven preauthored playback/catalog
modules, this scope binds all eight stereo status keys; the other 151
remain source-only. The route is a separate preview counterpart to the
English `/listening/#stereo-test` section, not an additional localized
whole-site page. The static sitemap-equivalent count remains 13 of 88.

### Appearance preferences (private opt-in)

Use `--include-onboarding --include-theme-preferences` to enable the
complete color appearance control throughout the Spanish preview.
It uses the existing native preferences dialog and the original System,
Light, Dark and Black controller, with six existing Spanish runtime
IDs and shared Spanish navigation labels. Escape closes the dialog
and returns focus; the preference stays on this browser origin. No
audio edition/format or backup controls are presented without the
complete catalog and private-library contracts.

### Listening and Smart Play help (private opt-in)

Add `--include-listening-guide` alongside `--include-onboarding
--include-stereo-check`. This completes the Spanish listening
documentation: preparation, accessibility and aphantasia, playback
and transcript choices, all base and Smart Play FAQs, optional
processing and all five device guides. The published Core guide pin,
current Smart Play help and generated settings supplement are recorded
in `listening-source.json`. Existing deep links and legacy anchors
resolve; the stereo check uses the working preview component.

The Spanish article describes Smart Play but does not introduce a
Spanish player, new audio, new captions, or a backup implementation.
It labels the original English guide/player as a separate handoff.
Learn, Start and the device guides navigate locally where a complete
Spanish counterpart exists. This yields 14 of the 88 published
sitemap counterparts in the private preview, plus the separate
stereo-check component route.

### Contribution and feedback (private opt-in)

Add `--include-contribution-guide` to the onboarding preview. The complete
Spanish contribution hub preserves the stable source-code, app issues,
function improvements, translation, website issues, future listening and
feedback sections. It retains the exact repository, GitHub issue and
approved Discord destinations. An explicit browser action reveals the
existing mail link. The preview does not contact any destination, and the
separately accessible no-script instructions still work.

### Android privacy and data handling (private opt-in)

Add `--include-android-privacy-guide` to the onboarding preview. The
Install page leads to the exact Spanish counterpart of the current
English policy: device-local storage and microphone access, public
download connections, deliberate exports and sharing, removing data,
and the original app support address. The source receipt pins both
texts. The standard renderer keeps the contact address visible without
automatically opening a mail client. This preview is not a changed
public policy, a Google Play listing update, or a new data practice.
