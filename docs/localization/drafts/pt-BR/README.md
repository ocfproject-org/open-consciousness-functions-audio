# Brazilian Portuguese website source drafts

Private-authoring layout only; these files are outside the site build inputs.
They are translation drafts, not native-speaker-reviewed or published wording.

- Website source: `29981b2361d742358d27376ccfda59b0e3e837ca` (English).
- Listening-guide core source: `22e65458a575e0a876a46f5d76b779521f758dc4`,
  `docs/LISTENING_GUIDE.md`, as referenced by the website's `site/source.json`.
- Five drafts translate their corresponding authored `docs/website/` files:
  Start, How OCF Works, Smart Play help, Glossary FAQ and Native Apps.
- `listening-guide.md` translates the core guide as adapted by the pinned
  English website renderer. Its dynamic audio-availability response and
  generated controls still need a localized rendering layer.
- `shell-messages.json` contains 34 website-shell, navigation and accessibility
  strings with exact English source values. The keys are authoring IDs only,
  not runtime wiring.

Preserve existing routes, fragments and recording IDs during integration.
Translated section headings are display labels, not new semantic anchor
identities. Keep `{{function_count}}` dynamic and retain exact English cues
when describing the English recordings only. Localized commands belong to
their actual matching recording and must not fall back to English. Before
publication, verify that the pinned app availability statements are still
current, that target-language labels match the actual controls, and that
accessible and legacy anchor behavior is retained. No build, tests, review
or deployment was performed by this draft.
