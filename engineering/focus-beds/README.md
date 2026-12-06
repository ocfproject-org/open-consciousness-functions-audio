# OCF Farfield focus beds

A separate asset pack for custom audio sessions, independent of guided or
Smart Play releases. Never change bytes under an existing tag. The first
pack contains Focus 10, 11, 12, 15 and 21; Focus 18 is deferred.

Each FLAC is a 20-minute circular period (48 kHz, 24-bit stereo). Use a
gapless player or the OCF builder to repeat it without downloading extra
hours. Each bed uses only the steady hold from a public Farfield preset,
with no introduction, wake-up, narration, or copied audio. Focus 11 is
Farfield's theta/SAM arrangement, not a claim of measured fidelity.
Preset names, exact hashes, engine revision, seed and quality checks are
recorded in the release manifest.

## Rebuild

1. Use a clean checkout of [Farfield](https://github.com/txus/farfield)
   at 019fb804f3b274359e13e8cc9ca3b8fcaf9701f3. Do not load private media.
2. Install the pinned requirements into a Python 3.12 environment and set
   PYTHONPATH to that checkout and this repo's scripts directory.
3. Run python -m unittest discover -s engineering/focus-beds/tests.
4. For each supported level, run python scripts/render_focus_beds.py with
   --focus LEVEL --presets /path/to/farfield/presets --output /path/to/staging.
   Use --smoke in a separate folder for short tests. Render one at a time.
5. Run python scripts/build_focus_beds_manifest.py /path/to/staging. Verify
   SHA256SUMS.txt, decoded FLACs, stereo, and the actual join. Stage a separate
   non-Latest draft, check uploaded sizes and SHA-256, publish, and validate
   the public URLs before referencing the assets from the app. Do not change
   the guided audio release or site. Use a new bed edition only when the
   audio changes or a new preset is added.

Farfield code and preset files: Apache-2.0, copyright 2026 Txus; the
release includes the upstream LICENSE and NOTICE. OCF's newly synthesized
bed audio is licensed CC BY 4.0: attribute OCF Project, generated using
Farfield by Txus, and link the release. No commercial recording is included,
and OCF and Farfield are independent of Monroe Institute and Hemi-Sync.
