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
