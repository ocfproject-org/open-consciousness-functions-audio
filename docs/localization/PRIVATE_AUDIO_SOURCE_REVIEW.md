# Private Audio text source review

This optional source-only helper produces the independent affirmation and historical
reading components required by Core's private generation review (#91). It does not
produce a runtime pack, publication descriptor, media receipt, timing, signature,
endpoint, or website deployment.

Run from a clean, exact Audio checkout. Put the independently reviewed pin file
and output outside the checkout:

```sh
python scripts/locale_generation_audio_review.py \
  --root . --core-revision <full-Core-SHA> \
  --audio-revision <full-Audio-SHA> --sequence 1 \
  --pins /tmp/review-pins.json --output /tmp/audio-source-review.json
```

The pin file has exactly schema 1, audioRevision, sourceSha256, sourceGitBlobs,
and englishSha256 fields. Both source maps must name all five producer PATHS.
Use independently reviewed exact source byte hashes and Git blob hashes, not
hashes copied from the proposed output. englishSha256 has affirmations and
historical component hashes from an independently reviewed baseline of the
canonical compact JSON serialization. Existing English wording/IDs and the
original source rows/order are unchanged. Additive English changes require
a separately reviewed baseline policy and updated pins; this tool never
self-authorizes its output.

The affirmation component carries stable category IDs, ordered canonical
lines and archived flags. Localized lines are joined by stable IDs, not
position; category display translations are not invented. The historical
component retains the original full source row and separate display copy;
the existing historical source validator checks provisional prefixes,
numerical tokens and the exact original source identity. Neither component
asserts recorded translations or changes user-stored data.

Decode audioBytesBase64 per locale/kind to exact bytes, and pass audioReceipts
and those bytes to Core's review_core_audio_generation adapter along with
independent canonical identity and English pins. The receipts have its exact
eight fields: kind, locale, sequence, coreRevision, audioRevision, sha256,
bytes and identities. The output remains private evidence, not App-admissible
or a trusted publisher manifest. Source checkout and English pin mismatch
fail closed; existing output cannot be replaced. All output is text metadata
only. No audio is fetched, generated or copied by this producer.

Tests exercise actual reviewed Audio source data, paired ES/PT-BR coverage,
all six receipt byte hashes, source and baseline substitutions, dirty
checkout, invalid sequence, lost/duplicate IDs and output preservation.
The existing browser-facing data and production site configuration are not
changed. The current tests pin the audited existing source blobs deliberately;
any later legitimate source update should receive an independent pin review.
