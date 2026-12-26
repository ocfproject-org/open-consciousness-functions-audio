# Per-platform installer link review (source only)

This local utility does not fetch, edit the live link manifest, or publish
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
