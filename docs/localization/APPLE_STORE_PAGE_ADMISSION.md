# Apple app privacy and support — prospective four-language admission

This adds a finite, auditable way to compose Apple public support/privacy
pages on the exact four-language website. **The prospective Apple policy
and support pages were first published on 2026-12-26 UTC.** Their ordinary
reviewed Apple source remains Alpha.288; this is not a signed Apple
availability claim, Store version selection, or Store privacy declaration.
The original approved review copy is byte-identical to
the eight held App #472 documents. It is retained separately so the
owner and reviewers can distinguish previously approved paragraphs from
the proposed factual additions.

## Confirmed facts and remaining engineering checks

The owner has confirmed the public publisher Michael Ramsey, operating
OCF Project; the existing support address ocf-app@ocfproject.org reaches
the maintainers; support messages and attachments are kept only as needed
for support, and deletion requests are honored. The owner does not
independently retain website request logs/analytics or Apple crash/
analytics outside standard provider services. These facts justify the
additive copy in `apple-store-pages-owner-facts.json`, which records the
exact ordinary Alpha.288 app source reviewed. They do not justify invented
addresses, response-time promises, additional retention periods, a claim
of no provider processing or a Store privacy-label declaration. Existing
provider, diagnostics, microphone, backup and file handling caveats
remain. The new conditional local Apple notification paragraph refers to
the reviewed source behavior, not a feature-availability promise.
Official published recordings and matching timed text retain the original
recording language.

The user-approved draft and confirmed factual scope supported the
separate prospective adoption recorded below. Any material wording
change requires further review. The prospective public policy may
precede Apple signing and Store release. Its scope is OCF when
used on iPhone, iPad and Mac, with an exact reviewed ordinary source
release/commit and explicit statement that it identifies neither a signed
nor a publicly available Apple version. Do not invent a covered marketing
version or build. For the eventual public signed candidate, independently
recheck source, SDKs, binary entitlements, behavior, release-specific
privacy and any Store privacy labels; update the covered version/build
and synchronize all eight site/App documents before App Review.

## Exact four-language baseline and review

The initial local review used website source
`66d7ff3857fcd50f061da67096a48ba30dc2ca70`. The first-publication plan
retains its exact reviewed activation base
`b0c32e3bb4fd5b6c7a3b85a6562fa0ea1c4b69f9`, Alpha.288 installer links
and the independently verified French deployment-shaped tree:

- 1,274 base files, SHA-256 tree fingerprint
  `806976c1a703d97023eb4d34ac4b1674f594b3baacf01dbe64174900d61515e6`.
- All twelve existing installer, Android privacy and feedback routes
  returned HTTP 200 across EN, ES, PT-BR and FR; all eight proposed Apple
  routes returned 404 before this draft. No new public readback is claimed.
- A complete Apple overlay adds only eight locale-specific support/privacy
  HTML pages and one navigation section to each of four existing installer
  pages. All 1,270 other files, Android policy and media remain identical.
  Review output contains only these twelve files; existing media is hashed
  as part of the base proof, not downloaded, copied or decoded.

Run source tests and generate the private noindex review:

```sh
PYTHONPATH=scripts python3 -m unittest \
  scripts/test_apple_store_pages_review.py \
  scripts/test_apple_support_navigation.py \
  scripts/test_apple_store_pages_admission.py
python3 scripts/apple_store_pages_admission.py review \
  /path/to/verified-fr-rehearsal/deployment-shaped \
  /path/to/verified-fr-rehearsal/receipt.json \
  --output /tmp/fresh-apple-review
```

The eight generated Markdown documents in the review output are the exact
copy for matching App review. They include the held pending-effective-date
notice, not a currently operative policy.

## Public-shaped candidate; actual deployment date and exact scope

For preliminary review of publication-shaped bytes, an independent
private candidate can use a prospective record with the expected
deployment date, `owner_approved: false`, `initial_publication: true`,
`first_publication_receipt_sha256: null`, `scope: "prospective-apple-source"`, `covered_version: null`,
`covered_build: null`, the exact ordinary app release
`v0.1.0-alpha.288` and source
`84ff10cf85db1c53a77ba1861306bf9abd634d8d`, and the two exact copy
hashes from the plan. It is not an adopted policy. The expected date is
only valid if the actual deployment occurs on that UTC date; otherwise
regenerate with the actual intended date and re-review the entire exact
candidate. In particular, a conditional December 26, 2026 local candidate
does not establish an effective date until deployed on that date.

```sh
python3 scripts/apple_store_pages_admission.py candidate \
  /path/to/verified-fr-rehearsal/deployment-shaped \
  /path/to/verified-fr-rehearsal/receipt.json \
  --adoption /path/to/private-prospective-record.json \
  --output /tmp/fresh-public-shaped-candidate
```

The candidate is publication-shaped for exact review but its receipt
always says `production_authorized: false`. It does not contain a fake
marketing version or signed App identity. For a future specific public
Apple version use `scope: "specific-public-apple-version"` and real
covered version/build, source revision and release tag, after actual
candidate and legal review. Never substitute a synthetic unit-test fixture
for a release or approval record.

## Normal Pages admission mechanics

Only after root reviews the exact final wording with the confirmed owner
facts, verify the intended publication date, actual reviewed source tag
on protected App main and current website base. Repeat the independent
candidate and confirm its exact tree. Preserve the separately approved
`apple-store-pages-review.json` bytes; write the explicit adoption record
with `owner_approved: true`, set `enabled: true`, and set
`candidate_tree_sha256` to the independently reviewed **initial**
public-shaped fingerprint. The compiler rejects missing adoption,
mismatched copy hashes, an initial-publication date different from current
UTC date, wrong same-run French proof or mismatched initial candidate
bytes *before* changing the disposable staging tree.

The normal workflow has a separate disabled-by-default Apple gate. When
enabled it confirms the reviewed Apple source tag/commit is on protected
App main, first uploads the original independently proven French artifact
unchanged, and then calls the exact composer on its disposable staging
directory. An independently named Apple proof and Pages artifact are
uploaded, with distinct IDs; deploy selection requires the separate
successful Apple proof/artifact and rechecks the initial UTC date right
before deployment. Pull requests cannot deploy. No manual overlay of
the live site, ad hoc deployment or alternate artifact is authorized.

The Apple policy is intentionally independent of future Android/Linux/
Windows installer updates. Every subsequent run validates the actual
current same-run French tree against the existing French plan and proof;
the historical Alpha.288 review-base fields are not a live Android
release pin. The deterministic overlay verifies exactly four existing
navigation additions and eight new routes; all other files must be
byte-identical to the verified base. After initial public readback and
reviewed adoption receipt, subsequent builds retain the approved Apple
source pin and effective date and recompute/verify the full current-base
transform, without requiring a legal copy change for ordinary download
link updates. Disabled workflow skips the overlay entirely, preserving
the existing normal source and deployment route.

The disabled Chinese #148 candidate uses the exact original French
four-language output as its input. Activating this Apple overlay changes
that input fingerprint. **Do not activate Chinese and Apple concurrently
with their older independent pins.** The normal Apple step leaves the original pure French artifact unchanged;
the separate Apple artifact is selected only when enabled. The Apple
workflow rejects concurrent Chinese activation until separately reviewed.
For a combined five-language launch, re-pin the actual combined ordering,
add Chinese Apple documents/navigation, and review both protected
deployment gates. A new prospective Apple source revision needs a fresh
source audit and explicit updated policy-source pins; an unrelated
ordinary installer source update does not.

After actual initial publication and anonymous readback of all eight
Apple routes, four installer navigation sections and unchanged Android
privacy pages, record the effective date and deployed exact receipt.
Then retain that effective date with `initial_publication: false` and
the exact `first_publication_receipt_sha256` in a reviewed follow-up for
subsequent site rebuilds; never reset the date silently. The original
initial candidate pin remains historical evidence; later outputs are
verified by exact deterministic transformation of the new verified base. The initial-date gate is deliberately fail-closed if the release
crosses UTC midnight. Confirm matched in-app Apple policy/support text and
correct public HTTPS URLs independently before entering Store metadata.
No Store privacy questions, public app submission, or Apple account
change is authorized by this source or its local receipts.

## Actual first publication and independent installer refresh

The first public Apple policy/support deployment is recorded in
[the exact public readback receipt](apple-store-pages-first-publication-receipt.json).
Actual protected website source dc58fd7bd3e49d4ba8080bcf2eb8fd3e2908ac8d,
Pages run 51979779505 attempt 2, deploy job 160724997675 completed on
2026-12-26 at 17:35:42 UTC. The date gate passed immediately before the
deployment, the separate Apple artifact was selected, and anonymous
public readback verified the same eight full Apple pages and four
localized installer navigation sections, eight unchanged existing
Android privacy/feedback pages, and Chinese root absent. The approved
first-publication receipt SHA-256 is
b8ed445b67734068a5313e2cf6404e8545600fb443f0a0578d50c56ca4398c83.
The initial exact Apple tree fingerprint remains
aa23520eab433d4018169b5ca3d876432379f97cf40491a0ef565b0e4d9e4171.

This follow-up binds the actual receipt and marks subsequent
publication, preserving the exact effective date, prospective
Alpha.288 policy source and eight Apple policy/support pages. The
ordinary verified Alpha.289 installer refresh changes only the four
installer articles' version-bearing destinations. Actual mobile browser
acceptance also found the long reviewed App source hash could overflow
at 375px. A narrow paragraph `overflow-wrap: anywhere` CSS correction
intentionally changes the eight Apple page HTML style bytes, without
changing any visible policy/support wording, date, source hash, links,
navigation semantics or the historical first-publication receipt. Both
actual publicly read-back signed Alpha.289 Android packages contain the same four
reviewed French text payloads; the separately projected French source
uses the exact Alpha.289 App revision. No new Apple covered version or
signed availability claim is implied, and no Chinese website route is
admitted. The normal pipeline verifies the current same-run French
artifact and computes the separate Apple transform rather than
reusing the original initial candidate hash as a live installer pin.
