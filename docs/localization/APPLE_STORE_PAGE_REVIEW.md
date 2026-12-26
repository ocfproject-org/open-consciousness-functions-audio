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

## Alpha.288 independent forward and support-only review

Current actual website source main is
`66d7ff3857fcd50f061da67096a48ba30dc2ca70`; both the source review and
the four-locale production Pages artifact remain independent. The exact
published Alpha.288 website tree contains 1,274 files with fingerprint
`806976c1a703d97023eb4d34ac4b1674f594b3baacf01dbe64174900d61515e6`.
Anonymous HTTPS GET on each EN, ES, PT-BR and FR Apple privacy/support
route returned 404. The existing installers, Android privacy and project
feedback routes each returned 200. The Android privacy page already
publishes the project support email as plain text. This confirms the
public address, not mailbox monitoring, retention or response practices.

The exact approved **draft** copy in the review JSON is byte-for-byte
identical to all eight App #472 proposed bundled policy/support texts.
Preserve it rather than inventing new legal statements. It is not an
operative policy and has no approved effective date or covered public
Apple version.

For a narrow navigation review independent of legal adoption:

```sh
PYTHONPATH=scripts python3 -m unittest \
  scripts/test_apple_store_pages_review.py \
  scripts/test_apple_support_navigation.py
python3 scripts/rehearse_apple_support_navigation.py \
  /path/to/exact-reviewed-alpha288-pages-tree /tmp/new-support-only-overlay
```

This produces **only eight HTML files**: four new locale-specific
support review pages with noindex and localized pending privacy notices,
and exactly four installer pages with a single added support section.
It does not produce a complete website or copy media; all unchanged
base files are represented by their existing digests. It rejects any
different baseline. The private virtual combined-tree proof is not a
deployable Pages artifact. The English privacy route and its other three
translations remain absent in the support-only overlay; the approved
privacy copy is retained only in held review source. Each new support
page has its own accessible headings, locale switcher, public external
support links and a return to the corresponding installer page. The
support page does not link to a nonexistent Apple policy. Existing
Android privacy and existing installer download destinations are unchanged.

For an actual support-only publication, the separate owner must confirm
the published monitored contact and the wording's continued accuracy.
Integrate just the reviewed support routes and installer navigation into
the normal production pipeline, using real same-run current website
source and exact baseline/updated output receipts. Remove the review
banner only after publication authorization. While Apple privacy remains
unadopted, visibly retain the pending notice and do not link to any
nonexistent policy URL. Do not set Store support metadata until the
actual four public HTTPS routes return 200 and link correctly. If needed,
use the already live project feedback route until support endpoints are
published. Do not substitute Android privacy for Apple privacy. A narrow
support-only publication would **not** make the public Apple listing ready
for submission.

## Current App source fact review (not a signed-binary audit)

The actual ordinary Alpha.288 App revision
`84ff10cf85db1c53a77ba1861306bf9abd634d8d` confirms:

- `lib/diagnostics.dart` fails closed without explicit valid local consent,
  disables new collection and has a separate clear action. Keep the
  existing reviewed diagnostic wording.
- `lib/native_backup_apple_io.dart` uses user-selected OS provider import/
  export and private prepared export files; no OCF cloud account is
  established. Apple/device and provider copies are not under app control.
- The iOS microphone purpose string says recording is user-selected and
  stays local unless shared; Mac Release entitlements specify sandbox,
  outbound network, selected read/write files, microphone/audio-input.
- The reviewed source has no ad/analytics or HealthKit dependency. App-owned
  iOS and macOS privacy manifests declare no tracking/listed collection
  and list required-reason APIs. These source observations are not a
  conclusion about Apple privacy labels, provider access or actual final
  signed framework dependencies.
- Public project download/catalog/companion requests and optional artwork
  retrieval can disclose request/IP information to hosting services.
  Do not change the approved network wording into an unconditional
  offline/no-network claim. Android Preview and desktop update code must
  not be advertised as Apple Store update features.
- New .288 native local reminders request alert/sound permission through
  the OS. The native channel uses OS notification scheduling, not an OCF
  remote push service; actual final signed binary/notification payload/
  device behavior still needs acceptance. Consider an explicit narrowly
  worded reminder paragraph only after the owner approves a factual
  update, and synchronize all four app/site documents. No such legal
  copy change is made here.
- Official audio and timed companion text remain in the actual original
  recording language. Translations are provisional text, not a claim of
  newly recorded local-language audio or public Apple availability.

Before the subsequent owner factual confirmation, outstanding adoption facts were publisher identity and legally required
contact information, actual support mailbox monitoring/access/retention/
deletion practices, provider/CDN request logging and access/analytics,
Apple analytics/crash/TestFlight feedback access, final signed SDK and
binary/permission/data-flow audit, covered standard Apple version and
effective date. The owner's approval of the draft wording is not
confirmation of these facts. Preserve the exact reviewed wording and
complete these gates before adopting a legal policy or declaring Store
privacy details. No account metadata, legal declaration, public site
source or deployment instruction has been changed.

## Subsequent owner factual confirmation

The owner confirmed the publisher is Michael Ramsey operating OCF Project,
the existing ocf-app@ocfproject.org reaches maintainers, support emails and
attachments are kept only as needed to provide support, and deletion
requests are honored. The owner does not independently retain website
request logs/analytics or Apple crash/analytics beyond standard provider
services. These facts are distinct from the earlier approved draft wording.
See [the separate prospective public policy/support admission path](APPLE_STORE_PAGE_ADMISSION.md).
The original approved text remains unchanged and available for comparison.
No support SLA, invented public Apple version, signed binary, effective
date, legal adoption or public policy submission is inferred.

The separate admission source now includes a disabled normal workflow hook;
if explicitly enabled it uploads a distinct Apple-overlay artifact only
after the original French artifact has been verified and uploaded. The
original review-only renderer and source copy remain held. See the
admission guide for the independent prospective source pin and subsequent
ordinary installer-update behavior.
