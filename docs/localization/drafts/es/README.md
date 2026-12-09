# Neutral Spanish website source drafts

Draft only. These files are outside website build inputs and have not
had native-speaker review or been wired into the public site.

- Website source: `29981b2361d742358d27376ccfda59b0e3e837ca`.
- Core guide source: `22e65458a575e0a876a46f5d76b779521f758dc4` from
  `site/source.json`.
- `start-here.md`, `native-apps.md`, `how-it-works.md`, `smart-play.md`
  and `glossary.md` translate the corresponding `docs/website/` copy.
- `listening-guide.md` drafts the website adaptation of the core
  `docs/LISTENING_GUIDE.md` with the common questions and section changes
  found in `scripts/build_public_site.py`. The renderer's dynamic audio
  availability answer still needs a localized, count-aware template.
- `shell-messages.json` pairs the observed English shell strings with
  proposed semantic keys and Spanish values. These keys are authoring
  IDs only; no runtime message registry exists yet.

Markdown links are written for the corresponding published page, not
for browsing this source directory. Keep those path and fragment
identities when integrating, including `choose-your-path`,
`stereo-test`, `headphones-and-stereo`, `commands-and-cues`,
`imagery-is-not-required`, `transcripts`, `common-questions`,
`energy-ball`, and the existing listening permalink aliases. Treat
translated headings as display strings rather than auto-generating
new semantic IDs. Do not replace `{{function_count}}` with a static
count. Names of legacy English commands quoted from English recordings
remain exact; this must not become a fallback for Spanish-authored
recording instructions when those editions become available.

Remain outside the first pass: generated Home and Start cards, stereo
test control/status and device-specific pages, Preferences and backup
UI, search, Smart Play player controls, Learn knowledge base, practice
pages, footer variants and dynamic messages, complete per-function
integration, and language routing/metadata. Recheck platform availability
statements before review or integration rather than assuming they are
current. No preview or tests were run for this source-only checkpoint.

## Untranslated route inventory at the pinned website revision

No routes are localized at runtime by this commit; the list below is the
editorial coverage gap, not a list of published locales.

| First-party route or group | Remaining Spanish work |
| --- | --- |
| `/` | Entire generated home page, its title/metadata, cards, preparation and stereo prompts. |
| `/start/` | The authored article is drafted; generated path cards, preparation acknowledgement, and UI state are not. |
| `/functions/`, `/functions/<function-id>/` | Library UI, category/edition controls, search labels and states, player and transcript controls, generated detail sections and all 59 canonical function content bindings. |
| `/preparation-learning/` | Dedicated generated page, learned controls, copy from the core resource, and actual edition language badges. |
| `/function-chains/`, `/practice-chains/` | Chain descriptions, steps, search/filter UI, dynamic status, and compatibility redirect text; keep existing chain IDs/fragments. |
| `/quick-reference/`, `/relationships/`, `/historical-names/` | Generated tables, filters, instructions, accessibility labels, and relationship text; keep documented historical names as source records. |
| `/downloads/` | Generated release/edition/asset presentation and filtering, download help, and search/empty states; keep asset identity and checksums. |
| `/listening/` | Draft has guide and common questions; generated stereo test, setup cards, dynamic catalog answer, accessibility announcements and audio player UI remain. |
| `/listening/android/`, `/listening/ios/`, `/listening/linux/`, `/listening/macos/`, `/listening/windows/` | The five OS-specific source pages and appended help links. |
| `/how-it-works/`, `/native-apps/`, `/glossary/` | Authored articles are drafted; generated page metadata/TOC and glossary links into Learn are not. |
| `/learn/`, `/learn/glossary/`, `/learn/faq/`, `/learn/sources/`, `/learn/history/miranon/` | Knowledge base content, classification, metadata and search/filter UI. |
| `/affirmations/`, `/my-morning/` | Editorial and catalog material, editing and playback UI, state, validation and accessibility announcements. |
| `/about/`, `/get-involved/`, `/changelog/`, `/privacy/` | Entire route content plus generated contributor/feedback controls; privacy translation requires appropriate review. |
| All routes | Runtime bindings for the proposed Spanish shell, page metadata, navigation and accessibility variants, Preferences/site-backup UI, locale selection, fallbacks, and publication wiring. |

Exclude technical experiments, raw release files and historical evidence
from a website chrome translation. In particular, a translated guide
does not change the published language of any audio, transcript, historical
document, or downloadable file.
