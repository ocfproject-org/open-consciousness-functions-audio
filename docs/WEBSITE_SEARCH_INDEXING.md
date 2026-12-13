# Search indexing audit and staging gate

Audit baseline: the live Pages deployment of `e6b8fa72af8e593e9aa19bdcdd550adadbd4f80f`
([Pages run 47698751623](https://github.com/ocfproject-org/open-consciousness-functions-audio/actions/runs/47698751623)).
Staged changes are not deployed.

## What the report does and does not establish

The supplied “All known pages” export gives counts only: 60 redirects,
13 canonical alternates, 3 duplicates without a user-selected canonical,
and 46 crawled but not currently indexed. It does not name the URLs. Google
[explains these groups](https://support.google.com/webmasters/answer/7440203):
a working redirect or correctly declared alternate is ordinarily not indexed
as a second page. Do not undo working redirects or remove canonical tags just
to change report totals.

The three duplicate examples were supplied separately and classified below.
For any future unexplained case, obtain example URLs. In [URL Inspection](https://support.google.com/webmasters/answer/9012289)
capture the user-declared and Google-selected canonical, last crawl, and
indexing status. A fresh crawl from outside Search Console can test the
current HTTP and HTML signals but cannot reconstruct Google's indexed view
or promise indexing. No indexing or validation requests were submitted.

## Verified independently

- The live sitemap has 88 unique URLs. Each directly returns HTTP 200 and
  declares one matching self-canonical and matching Open Graph URL, with
  no conflicting HTML indexing or redirect directive. No two sitemap pages
  had identical normalized main-text content. Robots points to the expected
  sitemap and does not block these pages.
- HTTP, `www`, the direct GitHub Pages host, and a sampled unslashed directory
  return permanent redirects to the intended HTTPS URLs. `index.html` and
  sampled query variations use the clean canonical and are excluded from the
  sitemap. The intentionally unsitemapped Practice Chains alias points to
  Function Chains and keeps its existing noindex directive and legacy navigation.
  An unknown URL returns a proper 404; experimental pages remain out of the sitemap.
- One conflicting signal was verified: the Home link in the header and footer
  of all 88 sitemap pages pointed to the duplicate `/index.html` rather than
  the canonical `/`. Google's [canonicalization guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
  recommends linking internally to the canonical URL. A separate earlier staging experiment
  pointed both shared Home links to the site directory, preserving subpath
  staging and local navigation. This Browse draft does not ship that change or remove or redirect `/index.html`,
  change canonical tags, or change existing deep links, sitemap, or any native
  app-facing static endpoint. It is **not** proof that any of the three
  Search Console examples were fixed.

## Three reported duplicate transcript URLs

The exact reported URLs are plain-text companions, not missing or duplicate
HTML guide pages. Each serves HTTP 200 with `text/plain; charset=utf-8` and
matches its published byte count and SHA-256. Each is byte-identical to an
intentionally retained edition-specific companion for the same recording
family, as well as to its own original GitHub Release file.

| Recording | Reported edition and asset ID prefix | Byte-identical edition and asset ID prefix | Canonical HTML guide |
| --- | --- | --- | --- |
| Injury Response | 0.2.0 `53e4daebc36e` | 0.1.0 `250f59e47501` | [OCF-EMG-001](https://ocfproject.org/functions/OCF-EMG-001/) |
| Sex Drive | 0.2.0 `bd9e443ca55d` | 0.1.0 `e1f09599a96d` | [OCF-BOD-012](https://ocfproject.org/functions/OCF-BOD-012/) |
| Preparation Learning | 0.1.0 `e93a8fa17035` | 0.2.0 `03452138a52f` | [Preparation Learning](https://ocfproject.org/preparation-learning/) |

All three raw files are intentionally absent from the sitemap; the HTML guides
are included and self-canonical. The native app requests the exact
`/transcripts/asset-<id>.txt` for a chosen edition, rejects redirects, and
checks the manifest's SHA-256 and byte count. Retain all raw URLs and their
exact bytes, including edition-specific IDs. The reported duplicate content is
confirmed and intentional. Google's actual canonical selections are not known
from this audit, and the Search Console status need not disappear.

[Google supports a canonical HTTP Link header for non-HTML files](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls).
The current [static GitHub Pages build](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)
does not set a per-file Link or X-Robots-Tag header, and adding HTML to a TXT
file would corrupt it. Keep the canonical guide pages discoverable and leave
raw companions out of the sitemap. Do not block them with robots.txt; that
[does not ensure deindexing](https://developers.google.com/search/docs/crawling-indexing/block-indexing).
If a header-capable host is ever independently warranted, a Link header to a
truly equivalent raw sibling could be considered. There is no need to change
hosting or transcript delivery merely to make this report count go away.

## Preserve deployed experiment bytes in a future approved build

The continuous Smart Play Energy Ball experiment is re-encoded by a standard
fresh build. The default local encoder produced different bytes than the
deployed Pages artifact, despite unchanged inputs. A website-only update
should not replace the deployed experiment MP3 or make its hash-named URL
vanish.

Recover `experiments/continuous-smart-play/stream.json` and its MP3 from the
exact `github-pages` artifact for run 47698751623 (or the corresponding live
URLs while they match the approved hashes). Check both before use:

| File | Published SHA-256 |
| --- | --- |
| `stream.json` | `256fc71a4467d6aafd3e341518b1abbd6f1b5b6eb2b05ef7f7d627931724a9e9` |
| `energy-ball-tuning-off-ebfc01b77be5e5e4.mp3` | `ebfc01b77be5e5e4f52d26487efd00baebc5f30b1f7c87920eb29865fc7e9461` |

Verify the manifest's filename, digest and byte count against that MP3. Copy
both unchanged into the build's experiment directory at the stage where they
would normally be generated, **before** generating site inventories and
receipts. Re-run site and browser validation and compare the packaged file
paths and hashes against the deployed artifact. Fail rather than falling back
to re-encoding on a website-only change. No production workflow, media source,
or deployment setting is changed by this correction.

That earlier staged preservation proof retained all 570 deployed file paths. Exactly
90 HTML files changed, only in their two Home-link targets, and the updated
build receipt changed. The remaining 479 files, including both experimental
files, catalogs, guide index, backups, redirects' supporting scripts and
Smart Play assets, matched the deployed artifact byte-for-byte.
