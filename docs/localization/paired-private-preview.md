# Paired Spanish and Brazilian Portuguese website preview

This is a local-only composition of the existing Audio #111 and #112 website
stages, with guide title, description, command cues and author-provided
procedure steps for all 59 functions per locale from Core #82. Historical
lookup-only labels are not presented as commands. The affirmation and My
Morning pages use each stage's strict 783-ID pack; existing English and user
favorite IDs are not rewritten. This is not a translated transcript/audio
release or complete site-wide localization.

1. In an isolated workspace, fetch Audio PR refs `refs/pull/111/head` and
   `refs/pull/112/head`; the script reads only the explicit commit pins it
   declares, never a moving branch or a mutable working copy. Fetch Core
   `refs/pull/82/head` and resolve its detached HEAD to the exact pin printed in
   the script. A source-only Git object checkout is sufficient.
2. Point `--english` at an existing generated English site including its site
   build receipt. Use a Python with PyYAML and the same Node executable as the
   established site generator.
3. Run:

   ```sh
   python3 scripts/preview_website_locales.py \
     --audio /path/to/audio --core /path/to/core \
     --english /path/to/generated-english --output /tmp/ocf-paired-preview
   python3 -m http.server --bind 127.0.0.1 --directory /tmp/ocf-paired-preview 8421
   ```

   Navigate to `http://127.0.0.1:8421/` with a test browser profile. The output
   writes a provenance receipt, guide index and routes for both locales, with
   noindex and crawler disallow metadata. Those are not access controls: do not
   upload the folder. The output contains neither a production index nor a
   production language selector.

An explicitly approved public-preview experiment would be a separate,
opt-in path and delivery review. Check up-to-date route and download
prerequisites, browser search and backup compatibility, and byte-for-byte
English output before it is shipped; record what content is staged vs public.
Do not publish the current stage directory or remove the reviewed production
exporter's canonical locale guard as a substitute for that decision.

For the guide browser regression, stop the manual server (if running) and use
the repository's installed Playwright tooling:

```sh
OCF_PRIVATE_PREVIEW_SITE=/tmp/ocf-paired-preview \
  npx --no-install playwright test --config playwright.paired-preview.config.js
```

This runs separately from the public browser suite and verifies both locale
indexes, every guide response, and exact representative cues in mobile Chromium.
