# Private Brazilian Portuguese affirmation stage

Run `/usr/bin/python3 scripts/preview_pt_br_install.py --output /tmp/new-pt-stage --include-affirmations-from /path/to/generated-english-site`.
This opt-in adds private `affirmations/` and `my-morning/` routes inside the existing Portuguese preview namespace. The supplied English site is read-only, and the shipping build never calls this path. Only the derived display text changes; canonical English validation, stable IDs, saved favorites, and backup schemas remain unchanged.

The pinned 783-row draft includes all four approved additions and 36 archived entries. The browser test checks text by ID, real search, four favorite toggles, My Morning navigation, backup export and clean-profile restore, a Portuguese malformed-backup error, and exact original English text after switching. Common interface labels are staged, but uncommon shared messages and other routes are not covered. Do not use this result as a site-wide locale activation decision.
