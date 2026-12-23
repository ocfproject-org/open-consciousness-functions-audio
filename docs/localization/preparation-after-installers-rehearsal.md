# Preparation mapping after an installer overlay (local only)

Do not stack two independently pinned overlays by assuming their output hashes
match. Order: admitted practice UI → exact installer overlay → Preparation
mapping. Keep the current disabled #128 admission and all workflows untouched.
The following commands make a new disposable copy; they cannot activate Pages.

## Three independent exact input objects

1. The production practice artifact from #131's successful main run
   51345065329, artifact 17667653275; verify its complete normalized fingerprint
   e462d67cacc68a674215fb64dbb48a4a1e597384dcd6c1ec1ab5069f15e5dcb9.
2. Pick one matching installer artifact, not a stale website clone:
   - `alpha.247-mixed`: live #131 run 51345065329 artifact 17667633484,
     fingerprint 186af570b5cbb039361fa050fd627d9001fe4489123a04e03b663c43ee0ff618.
   - `alpha.248-mixed`: valid **no-deploy candidate**, #132 guarded rehearsal
     51345512609 artifact 17669271042. Use its paired practice artifact
     17667229464 and verify the installer fingerprint
     4438db00181aa607d06d250b3aca815f511830b326ab7c30771c09f20268a1f0.
     This does not say that candidate is live.
3. The clean Staging checkout at exact source 9832da1de1193d178ef200ebfe96102b2486a1ad
   with parent 9f8b49b5f4956c7c29074784d00100f50dbc7719; fetch at least depth 2.

Use the existing approved artifact access on an isolated host. Unpack the
verified root artifacts into distinct sibling directories and recheck that the
actual artifact has not expired. Never use a URL-scraped substitute.

```sh
plan=docs/localization/preparation-sections-admission.json
python scripts/preparation_sections_after_installers.py "$plan" "$PRACTICE" "$INSTALLERS" "$STAGING" "$OUT" \
  --installer-receipt "$MATCHING_LABEL" --measure
python scripts/preparation_sections_after_installers.py "$plan" "$PRACTICE" "$INSTALLERS" "$STAGING" "$FRESH_REPLAY" \
  --installer-receipt "$MATCHING_LABEL" --output-sha "$INDEPENDENTLY_MEASURED_OUTPUT"
```

Do not invent the final output hash or update the plan from any failed result.
The receipt allows exactly three existing Preparation route config changes and
one added localized-fragment runtime. Every other path, especially the three
installer pages and the established app contracts, must be byte-identical.
The existing composer requires the untranslated shared route code match the
pinned original, and rejects stale source, missing anchors and new paths.

Use loopback only. Run `STAGE_URL=http://127.0.0.1:8000/ node scripts/test_preparation_sections.cjs`
against the new candidate; it verifies paired language fragment behavior and
the existing Listen anchor. Also run the existing installer-overlay browser
suite using the matching #131 or #132 source plan so all 12 installer links
and prior theme/selector behavior remain proven. At 390/1280 pixels verify
that the Preparation recording title, actual available language, and original
recording links match the pre-Preparation artifact and the new localized
transcript anchors are present; a translated text route is not new audio.
This local recipe has not yet been executed against either actual archive.
