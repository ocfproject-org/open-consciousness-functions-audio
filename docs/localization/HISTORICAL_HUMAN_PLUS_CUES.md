# Historical Human Plus reading cues

The display pack is an **unofficial provisional OCF translation**, not an
authorized localized Human Plus command guide, a transcript, or a claim about
what is spoken in any recording. Original English wording remains available
beside the translation. Saving or re-exporting a cue retains the canonical
historical ID and original wording. English and unsupported locales use the
existing display with no overlay.

- **es:** `Activa:` (ac-TI-va, [akˈtiβa]).
- **pt-BR:** `Ative:` (a-TI-ve, [aˈtʃivi] in a common Brazilian pronunciation).
- The colon marks a short reading pause. Keep order, repetition, numeric
  strings and closed/release/retrieval/cancel contexts. Do not replace these
  with current OCF commands even when source IDs, wording or purposes overlap.
- Plain-language historical titles are translated; branded names such as
  Nutricia and Möbius West remain recognizable.

The canonical shared display input is [historical-human-plus-cues.json](historical-human-plus-cues.json).
It pins the SHA of `scripts/morning_originals.json`: 65 historical command IDs
from 55 historical titles, including 12 individually archive-corroborated
English wordings and 53 project-recorded ones. None of the 15 expressly
excluded lookup aliases is added. No authoritative Spanish or pt-BR *cue-word*
source was found for these rows. The publisher lists some products in Spanish,
such as [De-Hab](https://hemi-sync.com/product/cambio-de-habitos-de-hab-album/);
that verifies edition availability only, not its spoken cue. No row is held
back from this provisional display batch due to lack of localized recordings.

`python3 scripts/historical_morning_translations.py` validates coverage/source.
Pass `--locale es` or `--locale pt-BR` to emit build-only projections for the
website or app. This draft does not activate or deploy either projection.
