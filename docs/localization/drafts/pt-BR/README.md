# Brazilian Portuguese Install and device preview

This is a private preview of the complete Install route, all five
platform audio guides, and the Android privacy policy (7 existing site
routes). It does not enable Portuguese website navigation, function
guides, Spanish/English content, player controls, or audio.

The platform and privacy drafts are reused from
`4993007b9422eb4c93a8d7d27d836fb05078b6ea`. The Install draft has been
reconciled to current signed APK, DEB, portable ZIP and personal-signing
IPA links, versions and checksums. It retains the test-channel policy,
no public standard macOS installer, and backup-before-update guidance.
Stable named asset and version values are supplied by the same source
contract as Spanish. Cue authoring is not in scope; no cue was translated,
generated, or relabeled as recorded.

Render into a new scratch directory outside the checkout:

```sh
scratch="$(mktemp -d)"
python3 scripts/preview_pt_br_install.py --output "$scratch/preview"
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$scratch/preview"
```

Stop the server and remove the scratch when finished. Pages rejects
the private route namespace and individual HTML marker. Public links
to untranslated guides are clearly identified as English.

Add `--include-listening-guide` to include the complete listening and
Smart Play help, site backup FAQs, optional audio processing and the
real local stereo check. The stable Listening Guide anchors and pinned
English article/supplement hashes are shared with the Spanish preview
receipt; the pt-BR prose and all feedback strings have their own
canonical drafts. The localized help explicitly links to original
English recordings and controls. It does not publish Portuguese
recordings, transcripts, cues, or a full localized player.

Add `--include-learn` alongside `--include-listening-guide` for all
five Portuguese Learn pages and 452 entries: glossary (154), FAQ
(95), practical tips (23), Sources (130) and historical Miranon (50).
Original authoring layouts are mapped by canonical ID. Links,
provenance, English recording cues and rights exclusions remain intact.
Brazilian Portuguese cues use **Ative** (a-TCHI-vi, with /t/ also used
regionally). No localized recording, private historical content, or
live locale is introduced. Original English player links remain exact.
