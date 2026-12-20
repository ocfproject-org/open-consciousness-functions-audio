# Private Spanish affirmation stage

Run `python3 scripts/preview_es_learn.py --output /tmp/new-es-stage --include-affirmations-from /path/to/generated-english-site`.
This opt-in installs Affirmations and My Morning under the private Spanish preview namespace, with no links from the public site. It does not enable a production locale or translate the separate canonical routine editor. The source and draft must match the pinned revision; no translated catalog is checked in twice.

The preview overlays text by stable function-independent affirmation ID only after the canonical English catalog validates. Identical Spanish display text may correspond to two distinct IDs. Preserve both IDs and both strings. Backup and favorites use the original public IDs; user input is never translated. The English pages and assets supplied by the caller are read-only.

The Chromium check requires the staged preview, plus the original generated English pages at the fixture root for language-switch verification. The stage binds Spanish copy for the sampled Preferences, backup, and routine controls. Error states tested include invalid backup JSON and missing custom cue text. The audit compares the visible Spanish and English UI in five common states; absence of shared English lines in those states does not establish exhaustive translation of rare errors, generated guide content, or other site routes. User-entered text and historical English cue text are not rewritten.
