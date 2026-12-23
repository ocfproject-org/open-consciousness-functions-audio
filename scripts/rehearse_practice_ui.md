# Spanish and Brazilian Portuguese practice UI admission

Source staging [#40](https://github.com/ocfproject-org/ocf-website-staging/pull/40),
published stage merge `9f8b49b5f4956c7c29074784d00100f50dbc7719`.
This follow-up leaves its production flag off. It does not edit the staged SHA
for Portuguese or Spanish activation, and introduces no deploy workflow.

The only producer is the existing Pages job. It builds and validates fresh
compact English/Spanish, Brazilian Portuguese, and Spanish library-repair
layers in that order. The practice patch may only consume the exact fresh
Spanish/Portuguese output `814d1b1103a6ba20c0cdb9be855d06527ed49d7ef735822c4c6230f487d87781`.
There are no historical artifact downloads in production. The admitted
practice candidate is `e462d67cacc68a674215fb64dbb48a4a1e597384dcd6c1ec1ab5069f15e5dcb9`.

The source manifest covers four localized HTML pages and six per-locale
presentation files. The overlay changes only localized title/metadata and
script tags in those HTML pages, replacing exactly the approved existing
fields. It does not change the surrounding markup, locale picker, asset/layout
links, canonical affirmation records, website catalog inputs, audio,
or saved routine source authority. All other files (1,091) remain
byte-for-byte identical. Both 783-line packs compare byte-equivalent after
removing only the new public category-label map.

Before considering an opt-in, run the existing official Spanish+Portuguese
procedures to get `ADMITTED_ES_PT`, then:

```sh
python scripts/practice_ui_admission.py docs/localization/practice-ui-admission.json \
  ADMITTED_ES_PT PRACTICE_STAGE FRESH_OUTPUT
PRACTICE_UI_REFERENCE=PRACTICE_STAGE node scripts/test_practice_ui_affirmations.cjs FRESH_OUTPUT
node scripts/test_practice_ui_morning.cjs FRESH_OUTPUT
node scripts/test_es_library_official.cjs FRESH_OUTPUT
node scripts/test_pt_br_official_routes.cjs FRESH_OUTPUT
```

The ES and PT practice suites run at 390px black and 1280px light. They check
all 12 stable category IDs, labels, accessible names, public deep links,
native browser titles/OG metadata, a favorite preserved between locales,
all current canonical cue choices, all 65 source-exact historical choices,
and the complete routine editing, storage, cancellation and recovery flows.
Set `PRACTICE_UI_STAGE=https://ocfproject-org.github.io/ocf-website-staging/`
to replay those two suites against the deployed stage. No personal text,
search or favorite is written to a public URL.

For baseline drift, revalidate the lower layers first. If a planned stage
change modifies an application-facing file or metadata fields beyond reviewed
slots, reconcile the source before updating pins; do not bless drift by editing
only digests or widen the presentation manifest casually. `--measure` is for
independent local proof after review only: joined Pages always checks the pinned
output. Roll back this patch without affecting either translation by disabling
only its own flag. Disable it before rolling back either lower layer.

Separate and intentionally unmodified: the live English route
`/affirmations/?category=gratitude` redirects to
`/affirmations/functions/?category=gratitude` (404) due to the legacy home
query handler. The ordinary English Affirmations URL and category menu still
work. Its legacy query handler, assets, and behavior remain untouched by this
localization patch.
