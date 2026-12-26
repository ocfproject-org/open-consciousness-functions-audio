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

## Native apps and supported channels

The [native app installation guide](https://ocfproject.org/native-apps/) lists
verified per-platform downloads and checksums. OCF Preview is the ordinary
GitHub test channel for Android, Linux, and Windows. Google Play Closed Alpha
is separate, requires opting in as a tester, and updates through Play.
The [experimental Android Labs](https://github.com/ocfproject-org/ocf-app-labs/releases)
channel has earlier-stage visual practices and may be less reliable; choose
ordinary Preview for routine testing. Apple personal-signing previews are
separate from any internal TestFlight testing; consult the installation guide
for verified public availability.

In a current ordinary app, open **Play → Quick Play** to choose a Focus bed or
compatible audio file and optional independently adjustable background; save
favorites or use **Create** for editable sessions and custom Focus journeys.
Open **Settings → Listening help** or the help icon for the installed version’s
guides. The [app repository’s feature guide](https://github.com/ocfproject-org/ocf-app#what-you-can-do)
and [real app screenshots](https://github.com/ocfproject-org/ocf-app#screenshots)
explain controls and platform boundaries. The website currently offers English,
Spanish, Brazilian Portuguese and French text; translations remain provisional
and published recordings retain their original language.

### Website screenshots

Actual headless browser captures from the verified four-language website
staging artifact for the Alpha.294 installer refresh (December 26, 2026).
These depict the website, not an installed mobile app or the public deployment
status. The [live site](https://ocfproject.org/) remains the availability source.

<img src="docs/screenshots/installer-en-alpha294-mobile.png" alt="Mobile-width English website installation guide showing direct GitHub Android Preview downloads for Alpha.294" width="300">

<img src="docs/screenshots/learn-fr-alpha294-desktop.png" alt="Desktop-width French website Learn page with localized navigation and knowledge articles" width="760">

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
