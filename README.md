# Open Consciousness Functions — Audio Library

[Open Consciousness Functions (OCF)](https://ocfproject.org/) is an independent,
open-source guided audio project. This repository maintains the website and
distributes published recordings for relaxation, focus, personal exploration,
and self-directed practice. It is not affiliated with The Monroe Institute or
Hemi-Sync.

## Start listening

- **New to OCF?** [Start here](https://ocfproject.org/start/), check your
  headphones with the stereo test in the [Listening Guide](https://ocfproject.org/listening/#stereo-test),
  and learn the [preparation](https://ocfproject.org/preparation-learning/)
  before using a function. You can skip the preparation session if you've
  already learned the official Human Plus preparation.
- **Find a practice.** [Browse & Listen](https://ocfproject.org/functions/) to
  read function guides, see the steps and cues, and choose an available recording.
- **Listen offline.** [Download MP3 or lossless FLAC](https://ocfproject.org/downloads/),
  or get edition notes, manifests, and checksums from
  [GitHub Releases](https://github.com/ocfproject-org/open-consciousness-functions-audio/releases).
  For the native player, see [how to install OCF apps](https://ocfproject.org/native-apps/).

[Send feedback or contribute](https://ocfproject.org/get-involved/) ·
[Help translate OCF (word fixes welcome)](docs/localization/README.md) ·
[Website changelog](https://ocfproject.org/changelog/)

## How the library is built

The [main OCF repository](https://github.com/ocfproject-org/open-consciousness-functions)
is the source of truth for function identities, cues, procedures, and approved
relationships. This repository owns the website's presentation, listening
guidance, and release catalog. Recordings are generated and reviewed through
the main project, then distributed as GitHub Release assets, not committed to Git.

A production build combines the exact source revision in
[`site/source.json`](site/source.json) with verified published manifests. Its
`site-build-receipt.json` records the build inputs and fingerprints. When a
published transcript is available, its audio-master fingerprint ties it to the
recording edition, and the build checks its size and SHA-256 before serving a
copy. Draft or canonical narration is not substituted for an edition's transcript.

<details>
<summary>Contributing, local builds, and release maintenance</summary>

### Contributing and verifying changes

Website, documentation, schema, and validation contributions are welcome
through pull requests. Keep stable identifiers and historical URLs intact.
To help with translations, use the [translation contribution guide](docs/localization/README.md),
which includes an easy correction form, file map, and optional AI prompt. The
[website maintenance guide](docs/WEBSITE.md) and
[PR validation workflow](.github/workflows/validate.yml) describe the build and
checks. Use Python 3.11 or 3.12 and Node.js 22. For the full Python suite,
install the Python dependencies from the pinned OCF checkout as shown in that
workflow. Run these commands from the repository root:

```sh
python3 scripts/validate_site.py
python3 -m unittest discover -s scripts -p 'test_*.py'
node scripts/test_catalog.js
node scripts/test_docs.js
```

A simple server over `site/` shows the checked-in files only, not the full
generated site:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

To reproduce the full site, check out the pinned main OCF source and install its
Python dependencies, refresh the catalog, and build a separate `verified-site/`
directory. Follow the current PR workflow for the Smart Play assets and
`ffmpeg` steps. The browser and accessibility gates use the generated site,
npm dependencies, and Playwright Chromium. The
[Pages workflow](.github/workflows/pages.yml) deploys the validated artifact
from main, not the raw `site/` directory.

### Catalog, checksums, and permissions

The [release format](docs/release-format.md) documents stable identifiers,
metadata, companion files, and checksums. Use
`sha256sum -c SHA256SUMS.txt` with the matching release files and their original
download names. The [publication guide](docs/PUBLICATION.md) and
[readiness notes](docs/release-readiness.md) cover the maintainer workflow:
offline verification first; separate permission for assets, voices, and
artwork; separate final publication approval.

Public download availability is not a blanket license to redistribute assets.
A verified render does not authorize publication. Do not add private recordings,
raw WAV masters, voice models, training data, reference material, or unapproved
audio or artwork to this repository.

</details>
