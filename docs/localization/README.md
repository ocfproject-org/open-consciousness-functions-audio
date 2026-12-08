# OCF website localization

[The locale registry](website-locales.json) records the English source and
ten planned website locale slots. It is an internal build-planning input,
not a list of translations currently available. The public site remains in
English at its existing URLs. The registry is outside the website build inputs
and does not generate pages, redirects, a language selector, or alternate links.

Start with neutral Spanish (`es`) and Brazilian Portuguese (`pt-BR`). The other
slots give the project broad language coverage; this is not a ranking by
speakers or OCF traffic. Use BCP 47 tags as IDs. Store right-to-left layout
direction for Arabic and Urdu separately from the language tag. A planned
locale's fallback is the existing English source, not a reason to publish an
English page under that locale or automatically redirect a visitor.

## Contributor workflow

1. **Pin the source.** Start from the English website commit and record its
   full SHA, the target locale tag, and the affected pages or message IDs.
   For material derived from the core OCF repository, record the matching
   `site/source.json` content-source commit as well. Keep recording and asset
   IDs distinct from display text; don't fork the catalog as a translation.
2. **Register, draft, and preview locally.** To add a new slot, add its BCP 47
   tag and layout direction as `planned`, set its fallback to `en-US`, and
   update the expected inventory in the registry test. Do not add it to the
   public navigation or change translation priorities while adding a slot.
   Keep draft files outside `site/` and
   `docs/website/` (for example under `docs/localization/drafts/<tag>/`).
   Inventory navigation, buttons, messages, accessible names, and editorial
   pages. For the first two locales, start with listening guidance, app setup,
   and common questions. Run the checks below and inspect a local-only preview
   at mobile and desktop widths. Check longer labels, fonts, keyboard and
   screen-reader navigation, and RTL where relevant. Make it clear when a
   translated guide still refers to English audio or transcripts.
3. **Get an independent native-speaker review.** The author may not approve
   their own translation. A native speaker of the relevant language/variant
   must check accuracy and natural wording against the pinned English copy,
   including safety instructions and OCF terminology. Record their approved
   draft revision and covered pages in the PR review. Changes to wording or
   the referenced source after review require a fresh review of affected copy.
   Until verified, translation PRs stay out of production. A draft PR in the
   public repository is still visible on GitHub; keep drafts local or private
   if they should not be public before review.
4. **Promote separately after review and publication approval.** Keep locale
   preparation and deployment separate. Only add reviewed pages to the static
   build, selectors, sitemap, service-worker cache and reciprocal `hreflang`
   links in the authorized promotion change. Check canonicals, alternate URLs,
   existing English bookmarks, links, and offline behavior. Do not redirect by
   browser language or call a translation service at runtime.

The offline registry check is part of the ordinary Python test discovery:
`python -m unittest discover -s scripts -p 'test_website_locale_registry.py'`.
