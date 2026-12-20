# Private Spanish affirmation stage

Run `python3 scripts/preview_es_learn.py --output /tmp/new-es-stage --include-affirmations-from /path/to/generated-english-site`.
This opt-in installs Affirmations and My Morning under the private Spanish preview namespace, with no links from the public site. It does not enable a production locale or translate the separate canonical routine editor. The source and draft must match the pinned revision; no translated catalog is checked in twice.

The preview overlays text by stable function-independent affirmation ID only after the canonical English catalog validates. Identical Spanish display text may correspond to two distinct IDs. Preserve both IDs and both strings. Backup and favorites use the original public IDs; user input is never translated. The English pages and assets supplied by the caller are read-only.

The Chromium check requires the staged preview, plus the original generated English pages at the fixture root for language-switch verification. This remains an interim stage: shared Preferences/backup controls and routine editor, additional copy, and broader Spanish language completeness must be verified before canary.
