# Spanish Browse and Listening readiness

The published Audio build pins Core
`22e65458a575e0a876a46f5d76b779521f758dc4`, which has 59 eligible English
function YAML files and zero Spanish function YAML files. Public Core
main `7c65f974f0620460db487cd05f6fea629f95019b` has 11 Spanish counterparts
against 59 English function files. The published website export validates
`en-US` and `ocf.public-site-guides/1` (see `validate_guide_export` and
`site/source.json`). Do not change that pin or pretend an English function
is translated as a fallback.

| Area | What is reusable | What still must be complete |
| --- | --- | --- |
| Browse/filter/results | 31 generated Browse + 12 extension keys and existing shared ranking/filter state | Canonical Spanish IDs, title, purpose, approved cue and search tokens for the covered function set; recording locale, edition and voice labels remain distinct; empty/no-audio cases and position/filter restoration |
| Function/recording | 48 generated Function + 41 Recording keys; original canonical function/command/recording IDs | Matched Spanish guide and cue identities; concrete edition/voice/locale and verified published transcript sidecars; do not pair Spanish cues with English transcripts or promise Spanish audio where none exists |
| Player and Smart Play | 159 shared catalog/player/backup keys and separate Spanish editor registry | Tie all visible player states to the exact approved audio/data path, published Smart Play bundles and setup; do not replay demonstration data or guess translations of verifiable media metadata |
| Shared appearance | Six theme keys in the existing runtime registry and common preferences label | Bound in the isolated preview. The 145 other shared runtime messages outside the eight stereo and six appearance bindings remain source-only |

Before enabling a public locale, validate per-function and per-recording
joins against public release receipts, English content/runtime parity,
and no mixed-language search or unmarked fallback. The preview never
replaces the English App-facing catalogs, source, download pages or
feeds. No change to operating language selection or indexing is implied.
