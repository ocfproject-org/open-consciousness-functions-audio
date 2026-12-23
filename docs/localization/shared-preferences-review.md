# Shared localized Preferences and backup review

Staging [#43](https://github.com/ocfproject-org/ocf-website-staging/pull/43) exact candidate
`46c2027d99de5bb18dc24c6bba467e7e88ae00df` has the original reviewed staging main as first
parent and a prior reviewed draft as second parent. The correction is one
shared locale routing projection: 89 Spanish and 90 Brazilian Portuguese
routes with backup, one standalone Spanish stereo tool excluded. The prior
175 routes used the English backup script, and the four practice routes
used incomplete localized scripts.

The staged replay checks all 179 script bindings and eight actual runtime
files against the reviewed parent, preserving canonical English files,
stable IDs/data keys, all href destinations, and the current audio controller
behavior including the active Smart Play guard. It is separate from the
affirmation interaction correction in staging #42; only exact script slots
are changed here. Use actual complete source checkouts and emitted artifacts,
never the retired private preview renderer.

```sh
node scripts/test_practice_ui_shared_preferences.cjs /path/to/stage /ocf-website-staging/
python scripts/rehearse_shared_preferences.py /path/to/approved-baseline /path/to/stage /path/to/new-output \
  --baseline-sha "$BASELINE" --measure
python scripts/rehearse_shared_preferences.py /path/to/approved-baseline /path/to/stage /path/to/replay \
  --baseline-sha "$BASELINE" --output-sha "$INDEPENDENT_OUTPUT_SHA"
node scripts/test_practice_ui_shared_preferences.cjs /path/to/replay /
```

Compose only after the complete approved root and earlier independent overlays.
If #42 is also composed, perform its own independent replay first or second;
the exact reviewed script slots are disjoint even on the four shared pages.
No existing Portuguese, Spanish library, practice, historical-cue,
Preparation, or native-download plan may be weakened or overwritten. The
whole output fingerprint must be measured and independently replayed. Test
the existing full site suite, current localized practice tests, and actual
new representative route backup/restore/preview/format tests before seeking
production admission. No active workflow or production configuration is
changed by this review.
