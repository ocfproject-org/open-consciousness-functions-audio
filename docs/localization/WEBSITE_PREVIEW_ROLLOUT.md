# Spanish website preview rollout

The default Pages build remains the verified English site and is retained as
the standard `github-pages` artifact. When the explicit rollout receipt is
enabled, the workflow assembles a separate, non-indexed Spanish preview from an
exact reviewed staging commit. It checks all 89 equivalent routes, preserves
English apart from the language navigation, and requires byte-identical app
catalog, guides and Smart Play data before it tests the actual candidate route.

A pull request can run validation, never deploy. On main, Pages selects the
additional artifact only after the original English acceptance and the
candidate browser tests have both passed. Audio and matched subtitles remain
the published English edition. The Spanish transcripts are untimed text.

Rollback: set `enabled` to `false` in `website-preview-rollout.json` and let
the normal Pages deploy publish the unmodified English artifact. The English
release output is retained alongside the preview in every enabled run.
Rebuild and recheck the staged language whenever protected app inputs or
English routes change. An old staged checkout is not a substitute for the
release pipeline's current English artifact.
