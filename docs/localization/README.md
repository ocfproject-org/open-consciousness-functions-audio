# Help translate the OCF website

You do not need to be a developer, write code, or translate an entire page.
A clearer word, a more natural sentence, or a corrected pronunciation can be
a valuable contribution. You can send your correction and let the maintainers
make the file changes, or submit a pull request yourself.

## Start here: suggest a correction without code

1. Open the affected page at [ocfproject.org](https://ocfproject.org/) and
   select your language. Copy the page address and the wording you want to fix.
2. Write your suggested wording in the language **as it should appear**. Explain
   what it means and why it is better. If you only know the correct word, that
   is fine: include an example sentence and tell us if it should change everywhere
   or only in this context.
3. [Submit a translation correction](https://github.com/ocfproject-org/open-consciousness-functions-audio/issues/new?template=translation-correction.md).
   You can use a single issue for a list of related corrections. No file
   editing, pull request, or AI access is required.

Copy this short form if you prefer:

```text
Language/variant: (e.g. Spanish, es; Brazilian Portuguese, pt-BR; French, fr)
Page address or section:
Current displayed wording:
Suggested replacement:
Intended meaning / why this sounds better:
Scope: this occurrence only, or other listed occurrences?
Optional: English source wording, function/command/affirmation ID, pronunciation.
```

For example, an illustrative report could say:

```text
Language: Spanish (es)
Page: https://ocfproject.org/es/
Current: Explora y escucha
Suggested: Explorar y escuchar
Reason: Use an infinitive for this navigation label.
Scope: nav.functions only; check whether a separate page heading needs review.
```

This is an example of a useful report, not an instruction to change the
existing Spanish wording. A correction about an activation cue should identify
the exact command and its role rather than globally replacing a word.

You can write the report in your own language. Share only short, public project
text; never include personal practice history, private recordings, exported
backups, or other people's copyrighted reference material.

### Which repository should I use?

| What needs correcting? | Where to report or edit |
| --- | --- |
| Website labels, buttons, menus, Listening Guide, Learn, FAQ, glossary, download/install help | [Audio/website issues](https://github.com/ocfproject-org/open-consciousness-functions-audio/issues) (this repository). |
| Canonical function title, description, guide steps, modern activation/secondary cues, complete self-recording script, or shared preparation | [Core issues](https://github.com/ocfproject-org/open-consciousness-functions/issues); see the [Core locale authoring reference](https://github.com/ocfproject-org/open-consciousness-functions/blob/main/locales/README.md) and [workflow](https://github.com/ocfproject-org/open-consciousness-functions/blob/main/docs/LOCALIZATION.md). The website and app are downstream consumers. |
| Native app menus, dialogs, buttons, notifications, editor prompts or app-only instructions | [App issues](https://github.com/ocfproject-org/ocf-app/issues) and the [app translation guide](https://github.com/ocfproject-org/ocf-app/blob/main/localization/TRANSLATION_GUIDE.md). Include the app version and OS. |
| Built-in affirmations or provisional historical Human Plus reading wording used in both website and app | [Audio/website issues](https://github.com/ocfproject-org/open-consciousness-functions-audio/issues). Include the affirmation or historical cue ID if known. |
| Spoken wording or transcript of an actual released recording | Audio/website issues, with recording title, edition and timestamp. Do not rewrite the transcript to match a new translation or claim that the existing audio is spoken in that language. |

If you are unsure, submit the issue where you noticed the problem. Maintainers
can route it to the canonical source instead of asking you to open duplicate
issues.

## Optional: use AI to help draft a correction

You can give an AI assistant a correction list and ask it to prepare an issue
or a reviewable patch. Paste only public project text and supply the relevant
public repository, page address or revision. You do not have to give the AI
access to your account, local files, recordings or personal data.

Copy and complete this prompt:

```text
Help me contribute translation corrections to Open Consciousness Functions
(OCF). Use the public source files and contribution guide in the repository
that owns each item.

Target language and regional variant: [language / BCP 47 tag]
Public page URL or app screen: [location]
Source repository/revision, if known: [repository / commit]
Corrections: [paste one or more current phrases and proposed replacements]
Intended meaning/tone or pronunciation: [explain in your own words]
Scope: [only this exact phrase / specified contexts / related occurrences]
Stable function, command, message or affirmation IDs, if known: [IDs]

First find each canonical source, compare the complete English context, and
list affected surfaces and identifiers. Keep English wording, original audio
and transcript identity, URLs, IDs, variables, placeholders, sequence, source
attribution and user data unchanged. Correct only the stated target locale;
do not globally replace a term without checking its meaning in context.
For cues, propose the complete natural-language phrase in its documented
locale convention; keep different activation, release, cancel, retrieval
and mode roles distinct. For an affirmation preserve the original meaning,
specificity, intensity and point of view.

Show the old and proposed wording with a short explanation. Flag uncertain
meanings or conflicting suggestions instead of inventing them. If preparing
a patch, edit only the canonical draft input files; do not edit generated
HTML, change source pins merely to silence a validator, publish a site,
generate translated audio, or change production settings. Do not claim
language review has been completed. List the appropriate validation checks
and what you actually ran.

Return a correction issue I can submit, or a minimal diff for human review.
```

Review the proposed wording yourself before sending it. AI helps find
occurrences, check consistency and apply verified fixes across a full locale;
it is not the authority on a language or an authorization to alter recordings.

## For contributors who edit files

### What is currently available?

English (`en-US`) is the canonical website source. Spanish (`es`, neutral),
Brazilian Portuguese (`pt-BR`) and French (`fr`) have provisional website text
admitted through the existing Pages rollout. The complete [French website](https://ocfproject.org/fr/)
is live; independent linguistic review and correction contributions remain welcome.
Source drafts and tests alone never authorize a new publication. Official
recordings retain their actual recorded language. An available
translated guide, personal reading script, cue display, or affirmation
does not imply that official audio has been translated.

The [website locale registry](website-locales.json) records the source and
planned locale slots, not a production availability list. Actual publication
is controlled by explicitly admitted artifacts, such as the
[Spanish rollout](website-preview-rollout.json),
[Brazilian Portuguese rollout](pt-br-pages-rollout.json) and
[French exact Pages rollout](fr-pages-rollout.json), with its separately
pinned [non-deploying French rehearsal](fr-pages-rehearsal.json).

### Find the right input

All paths below are relative to this repository. Replace `<tag>` with the
exact BCP 47 locale tag (for example `es` or `pt-BR`), not a translated name.
Do not modify the English source or a different locale just to make a
translation work.

| Surface | Canonical public source | Locale authoring input |
| --- | --- | --- |
| Start Here, How OCF works, Get involved, Privacy, Native apps, Smart Play articles, platform audio help | [`docs/website/`](../website/), including [`listening/`](../website/listening/) | [`drafts/<tag>/`](drafts/): matching Markdown drafts such as `start-here.md`, `native-apps.md`, `listening-guide.md`, and `listening/<os>.md`; keep matching public source receipts. |
| Website shell, language picker labels, navigation, audio controls, feedback, theme, accessibility/ARIA, stereo test | [`scripts/build_public_site.py`](../../scripts/build_public_site.py), [`site/assets/js/`](../../site/assets/js/), [`site/index.html`](../../site/index.html) | `drafts/<tag>/` message files, e.g. `shell-messages.json`, `playback-catalog-messages.json`, `stereo-check-messages.json`, `theme-preferences-messages.json`, `contribution-messages.json`. Use existing semantic IDs and source-bound records. |
| Learn glossary, FAQ, practical tips, source annotations, historical Miranon, overview and related labels | [`docs/website/knowledge-base.json`](../website/knowledge-base.json); see [editing guidance](../website/KNOWLEDGE_BASE_EDITING.md). | `drafts/<tag>/learn-*.json`; retain each section's stable IDs, cited titles/URLs and source fingerprint. |
| All public and archived built-in affirmations | [`site/assets/js/affirmations-data.js`](../../site/assets/js/affirmations-data.js) | [`affirmations-drafts/<tag>.json`](affirmations-drafts/). Keep all 783 stable catalog IDs (747 public, 36 archived) and their archival state. The app and website should project the same entries. |
| Historical Human Plus reading cues | [`scripts/morning_originals.json`](../../scripts/morning_originals.json) | [`historical-human-plus-cues.json`](historical-human-plus-cues.json) for Spanish and Brazilian Portuguese; [`drafts/fr/historical-morning-cues-candidate.json`](drafts/fr/historical-morning-cues-candidate.json) for French. Follow the [historical reading guide](HISTORICAL_HUMAN_PLUS_CUES.md). Do not alter the original English rows. |
| OCF function guides, function names, categories, cue roles, canonical narration and related-function relationships | [Core `locales/`](https://github.com/ocfproject-org/open-consciousness-functions/tree/main/locales); website pin [`site/source.json`](../../site/source.json) | Core `locales/<tag>/` source, then generated website and app projections. Do not hand-edit generated function records. |
| Released recording information, cover art links, timed transcripts and checksums | [`site/catalog.json`](../../site/catalog.json) and verified release manifests/edition sources | No translation of the original recording identity or source transcript. A localized untimed reading script is separate from a matched transcript. |

The locale drafts contain translations, not production build output.
Depending on the locale and surface, a separate projection, exact-input
receipt, and admission step makes the corrected text available. Do not
edit generated pages in the website staging repository or the deployed
site; report runtime issues here and correct the corresponding source.

### Standard workflow

1. **Find and pin the source.** Fork this repository, make a branch from
   current main, and identify the exact English source commit, affected
   locale tag, page/semantic/message IDs and source-bound file. For material
   derived from Core, record the current `site/source.json` pin and choose
   the relevant canonical Core file. Keep a correction list for reviewers.
2. **Choose terminology before a new locale.** For full-language work,
   document the native cue prefix and pronunciation with Core (not a
   mechanical substitution for “Plus”). Use explicit localized full phrases.
   Spanish and Brazilian Portuguese historical *reading* conventions are
   described in [HISTORICAL_HUMAN_PLUS_CUES.md](HISTORICAL_HUMAN_PLUS_CUES.md);
   French's provisional convention is explained in the [French source README](drafts/fr/README.md).
   The 65 historical command IDs keep the original English wording and
   provenance, distinct from current OCF cues; no provisional reading is
   represented as an authorized localized Human Plus recording.
3. **Edit the target draft.** In message JSON, keep the key and original English
   member; change the translated member only. Preserve placeholders, variables,
   Markdown links, targets, stable IDs, source receipts and file structure.
   When the actual English source revision has changed, reconcile the changed
   source text and regenerate a valid receipt from the exact source rather
   than hand-editing a fingerprint to force an old translation through.
4. **Check full scope.** For a new locale, complete the full UI, accessible
   names, messages, articles, help boxes, Learn/FAQ and glossary, practice
   labels, historical readings, affirmations and Core-derived guide/script
   batch before validation and activation. Use the same layout and features.
   For an existing language correction, check every affected context and
   surface; do not alter unrelated wording. Match the original meaning,
   specificity, example order and intensity.
5. **Preview and validate.** Use a disposable local artifact and the checks
   below. Check mobile and desktop widths, longer text, theme, keyboard and
   accessible labels, regional language selection and explicit override,
   equivalent anchors, search and filter results, storage, links, and original
   audio/recording metadata. Compare the existing English and other locale
   surfaces and immutable app-facing feeds.
6. **Open a pull request.** Include the locale, original wording, proposed
   wording, reason, changed paths/IDs, exact source revision and test results.
   Report any untested surface or uncertain wording. A native speaker for the
   actual regional variant should check accuracy and natural usage against
   the pinned source. Mark copy as provisional until reviewed; do not mark
   yourself or an automated check as independent language review.
7. **Publication is separate.** Maintainers may integrate complete provisional
   translations after technical validation and authorization while keeping
   appropriate provisional labels. Reviewed claims require independent
   language review and matching provenance. A PR or a local preview never
   deploys; production requires exact source/artifact admission, existing
   site and app compatibility, browser acceptance and the normal Pages
   approval/release gates. A translation is not an audio release.

### Local verification

Use Python 3.11 or 3.12 and Node.js 22, as used by
[the normal validation workflow](../../.github/workflows/validate.yml).
These focused commands are run from the repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_website_locale*.py'
python3 -m unittest discover -s scripts -p 'test_preview_es_learn.py'
python3 -m unittest discover -s scripts -p 'test_pt_br_learn_projection.py'
python3 scripts/historical_morning_translations.py
node scripts/test_affirmations.js
node scripts/test_docs.js
```

For a source-only Spanish Learn preview, or Brazilian Portuguese Install
plus Learn preview, create a fresh scratch directory and run **one** of the
following commands:

```sh
scratch="$(mktemp -d)"
python3 scripts/preview_es_learn.py --output "$scratch/preview"
# Or, in a fresh scratch directory instead:
# python3 scripts/preview_pt_br_install.py --include-listening-guide --include-learn --output "$scratch/preview"
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$scratch/preview"
```

Open `http://127.0.0.1:8765/`. Stop the server and remove only your scratch
directory when finished. Each renderer checks its exact source inputs; these
are intentionally narrow, loopback-only previews, **not whole-site or release
proofs**. See [Spanish preview instructions](drafts/es/README.md) and
[Brazilian Portuguese preview instructions](drafts/pt-BR/README.md).
For an exact French projection of all routes, see the
[French non-deploying rehearsal](drafts/fr/rehearsal.md), including the
separate Node 24 and pinned Ubuntu 24.04 lxml/libxml environment; the
historical base Pages build remains on its verified Ubuntu 26.04 runner.
Do not bypass a mismatched source pin; investigate what changed.

For the complete site build, setup, browser/accessibility checks and source
provenance, follow [WEBSITE.md](../WEBSITE.md),
[the validation workflow](../../.github/workflows/validate.yml), and
[the Pages workflow](../../.github/workflows/pages.yml).
Maintainers build and examine an exact isolated artifact with the same actual
locale admission and release gates before deploying; they do not publish a
partial language preview or substitute a different recording.

## Review checklist

- [ ] Correct repository, locale/variant, public context and stable IDs.
- [ ] Original English, recording identity, historical cues, links and user
  data unchanged.
- [ ] Full phrase meaning and cue role retained; no added claims or omissions.
- [ ] Affected screens/routes, dynamic labels, search and help consistent.
- [ ] Source pins and receipts match; relevant checks passed or limits noted.
- [ ] Draft/provisional/reviewed status is accurate; no publication implied.
