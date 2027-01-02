# Per-platform installer reconciliation (source only)

The original review utility does not fetch, edit the live link manifest, or publish
anything. Capture public GitHub release inventory JSON from
`ocfproject-org/ocf-app` (retain its immutable tags and exact assets), and place
the exact downloaded checksum bytes under `<directory>/<tag>/<checksum-name>`.
Do not supply a draft or authenticated unpublished asset.

```sh
python scripts/review_native_installer_links.py releases.json \
  docs/localization/native-apps-download-overlay.json ./checksums
```

It compares against the prior admitted source plan in all three languages to
prevent downgrade, chooses per platform/packaging slot, and checks both the
exact asset delivery URLs and each sidecar's byte count, SHA-256 and package
attestation. If the newest matching slot lacks a sidecar, it does not fall back
to an unverifiable link. It reports the release-page fallback and leaves the
existing plan untouched. A listing snapshot must span the currently linked
older release cohorts as well as new releases; this is not proof that no other
release has shipped.

Use the resulting receipt as input to a later, separately reviewed copy and
admission update, normally batching several releases instead of creating one
manual version bump per app merge. The existing overlay and Pages gates are
unchanged. Before requesting publication, verify actual package bytes,
signing/platform requirements, exact localized copy and URL picks, and a fresh
three-route-only native overlay rehearsal, then the separate French projection
and Apple support/privacy overlay with independently measured complete
baseline/output fingerprints. At the final four-language artifact, an
installer-only refresh changes exactly the four localized installer pages. No generated artifact is trusted because this CLI
ran. The report deliberately does not make any of those claims.

## Generate an independently pinned source candidate

The source renderer now reads the explicit `native-apps-release-pins.json`
instead of one shared version literal. It still requires the exact ordered URLs
from those pins, all locale bodies, the same old baseline, and exactly the
three permitted overlay routes. The same independent pins are checked by
the four-language browser test. The current versions and actual rendered
pages are unchanged by this tooling update.

Once the requested ordinary release assets are actually public, run the
source-only candidate generator on Pop!_OS or a similarly provisioned
Linux development host. Its arguments are the exact previous immutable
three-language **github-pages-with-native-apps** artifact, the exact previous
four-language **github-pages-with-french** artifact (before the Apple overlay),
and a fresh output directory. Use the recorded production run and verify
artifact archive digests before unpacking; the generator itself independently
verifies both complete prior tree hashes against the existing French admission
plan. Select explicit published tags (not a guessed future version); all
selected slots are independent except the signed Android ARM64/x86-64 ABI pair.
The independently signed ARMv7 Preview has its own version pin and receipt.

```sh
python3 scripts/reconcile_native_installer_links.py \
  --tag 332 --android-sdk "$ANDROID_SDK_ROOT" \
  /path/to/prior/native-apps /path/to/prior/french /tmp/installer-review
```

The example version is illustrative, not an announcement or a recommendation
to publish it before acceptance. To refresh only one already admitted
desktop format, add `--platform linux-deb`, `--platform windows-setup` or
`--platform windows-zip`; repeat the option for other formats. The Android ARM64/x86-64 pair requires
both `--platform android-arm64 --platform android-x64` at the same version;
a partially visible pair fails closed. The 32-bit ARMv7 Preview can be
selected independently with `--platform android-armv7`. A newer personal-signing IPA or
changed French text payload needs independent capability/content review,
not a version substitution. The explicitly selected release inventory is
not a claim that no later release exists.

The generator anonymously retrieves exact public release/tag metadata,
rejects drafts and non-prereleases, verifies actual streamed package bytes
and checksum bytes against exact asset IDs/digests, and confirms stable
public release identity afterward. Android additionally requires the
public paired update receipt (or the separate exact ARMv7 update receipt),
actual historical signer, manifest version,
package, ABI and exact previously pinned French payload hashes; desktop
checks validate ordinary package shape and version where supported. No
credentials, music, Store uploads, release mutations or network requests to
arbitrary release-provided hosts are needed. An interrupted or inconsistent
read produces no candidate. A local SDK is needed only when changing
Android; no installation is performed.

The fresh output contains five candidate source files under
`docs/localization/` and `installer-candidate-receipt.json`. It does **not**
write the checkout, modify any input artifact, commit, submit a PR, or deploy.
Its expected native and French tree fingerprints are independently measured by
replacing only the exact old release link/checksum/visible version/install
filename in each old admitted HTML paragraph. The admitted French
text-generation source stays pinned: new signed Android binaries may use it
only after the four exact text payload hashes match. The existing separate
French projection and Apple support/privacy gates still must run normally.

Review the receipt and source-only diff, copy only the candidate source files
into an independent branch, and let the existing full protected-site workflow
render and verify the result. A candidate receipt deliberately sets
`production_authorized=false` and `browser_artifact_verified=false`; it does
not constitute a passing browser rehearsal. A merge remains subject to the
existing required hosted checks, and the actual anonymous pages must be
verified after deployment. Keep the previous artifacts and published package
cohorts intact. This avoids hand-editing six version literals or manually
recomputing the two tree fingerprints, without weakening any admission gate.

## Detect additional assets on an already published tag

The existing release monitor should check actual public prerelease inventories on
normal ticks, not only when a new tag appears. For each observed current or
newer public version, pass its number to the read-only eligibility check:

```sh
python3 scripts/monitor_native_installer_drift.py --version 386
```

Keep any pending or previously queued asset-set SHA-256 in the monitor's existing
receipt state (an optional JSON list passed with `--seen`). The hash binds the
exact relevant package, checksum, and updater-receipt asset IDs and digests,
release ID and tag commit, not unrelated assets or download counters. Recheck a
partially published tag on subsequent ticks. Android ARM64 and x64 become eligible
only together with verified public checksums and their matching paired receipt;
ARMv7 is independent with its own verified receipt. Desktop formats are
independent. A newer incomplete matching slot keeps its previous published link.

This observation verifies only metadata and small sidecars. It must not be used
as package or publication approval. For each eligible version/slot group, use
the existing candidate generator, validate complete package bytes and actual
source/hosted/browser proofs, review the normal PR, then verify live pages.
Deduplicate against existing pending candidates and deployed pins; if a job
fails, reconcile its actual state before retrying. Do not publish an incomplete
package cohort or invent a version for any platform.
