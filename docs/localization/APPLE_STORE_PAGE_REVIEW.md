# Apple-specific legal/support route review — publication hold

This draft does not alter the existing production Pages builder, workflow,
French exact-tree receipt, Android /privacy/ route, or any public content.
It renders **eight isolated, noindex review pages** (EN, ES, PT-BR, FR)
at their proposed public path structure. Run only into a new temporary
directory outside the repository:

```sh
python3 scripts/build_apple_store_pages_review.py --output /tmp/new-apple-store-review
python3 -m unittest discover -s scripts -p test_apple_store_pages_review.py
```

Content is the exact proposed English copy from App #469; new ES, PT-BR
and FR translations are provisional editorial drafts. Cross-link language
variants and platform privacy/support paths; no Android page is modified.
Do not upload these review outputs or add the review renderer to Pages.
The release website has exact French and pre-French tree gates. Once the
owner confirms policy facts/contact/retention and translations, the exact
matching signed release SDK and data flows are verified, and written policy
is adopted with effective date and version, integrate into a separate
reviewed production builder update with new explicit tree receipts; preserve
every existing locale and file except approved navigation additions. Await
actual production deployment, HTTPS readback and matching app bundled policy
before setting Apple privacy URL or store metadata. No Store edits here.

Minimum owner review: confirm monitored published support address and
required publisher/contact details, support correspondence retention/access/
deletion practice, actual provider logs/analytics access and Apple
analytics/feedback access. Existing Developer upload credential does not
authorize marketing metadata changes; authorized Account Holder or
appropriately scoped separate Marketing access is required only for later
metadata entry. Keep all existing signing/release holds.
