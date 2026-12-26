"""Compose the exact Apple policy/support overlay; no deployment credentials.

Disabled by default. The private review mode cannot produce an authorized
publication. The normal Pages pipeline may apply an enabled, independently
reviewed exact plan only after the existing four-locale proof succeeds.
"""
from datetime import date, datetime, timezone
from hashlib import sha256
import argparse
import html
import json
from pathlib import Path
import posixpath
import re

from build_apple_store_pages_review import (
    INSTALL_LABEL, LANGUAGE, LANGUAGE_LABEL, NOTICE, PREFIX, ROOT, SOURCE, body, route
)
from preparation_sections_admission import fingerprint, inventory
from rehearse_apple_support_navigation import install_path

FACTS = ROOT / "docs/localization/apple-store-pages-owner-facts.json"
PLAN = ROOT / "docs/localization/apple-store-pages-admission.json"
FIRST_PUBLICATION = ROOT / "docs/localization/apple-store-pages-first-publication-receipt.json"
FR_PLAN = ROOT / "docs/localization/fr-pages-rollout.json"
REVIEW_COPY_SHA = "3e0d5d2809b7901e2ad9abdb6c8c6616c024bb1f1299811316168411dc05096c"
KINDS = ("privacy", "support")
ANCHOR = b"</article>"
NAV_ID = b'id="apple-app-support-privacy"'
FACT_KEYS = {
    "scope", "publisher", "logs", "reminders", "recordingLanguage", "supportPublisher",
    "effective", "covered", "build", "pending", "nav", "feedback", "home",
    "sourceReviewed", "sourceQualifier",
}


def digest(raw):
    return sha256(raw).hexdigest()


def source_bytes(path):
    # Git checkouts on Windows may translate tracked UTF-8 text to CRLF.
    return path.read_bytes().replace(b"\r\n", b"\n")


def pin(value, length):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{%d}" % length, value):
        raise ValueError("Invalid exact source/tree pin")
    return value


def load_copy(plan):
    approved, facts = source_bytes(SOURCE), source_bytes(FACTS)
    if digest(approved) != REVIEW_COPY_SHA or digest(approved) != plan["approved_draft_sha256"]:
        raise ValueError("Previously approved review copy changed")
    if digest(facts) != plan["owner_facts_sha256"]:
        raise ValueError("Owner-fact wording changed; review and repin explicitly")
    raw = json.loads(approved)
    supplemental = json.loads(facts)
    if (raw["status"] != "REVIEW_ONLY_NOT_PUBLISHED"
            or supplemental["status"] != "OWNER_FACTS_CONFIRMED_WORDING_REVIEW_REQUIRED"
            or supplemental["approvedDraftSha256"] != REVIEW_COPY_SHA
            or set(raw["locales"]) != set(PREFIX)
            or set(supplemental["locales"]) != set(PREFIX)):
        raise ValueError("Wrong source review hold or locale set")
    for locale, values in supplemental["locales"].items():
        if set(values) != FACT_KEYS or not all(isinstance(s, str) and s.strip() for s in values.values()):
            raise ValueError(f"Incomplete factual additions: {locale}")
    return raw["locales"], supplemental["locales"]


def validate_plan(plan):
    if set(plan) != {"schema", "enabled", "base", "approved_draft_sha256",
                    "owner_facts_sha256", "adoption", "candidate_tree_sha256"}:
        raise ValueError("Unexpected Apple admission fields")
    if plan["schema"] != 1 or type(plan["enabled"]) is not bool:
        raise ValueError("Expected explicit Apple publication gate")
    for key in ("approved_draft_sha256", "owner_facts_sha256"):
        pin(plan[key], 64)
    base = plan["base"]
    if set(base) != {"website_source", "website_release", "tree_sha256", "files"}:
        raise ValueError("Unexpected baseline fields")
    pin(base["website_source"], 40)
    pin(base["tree_sha256"], 64)
    if (not re.fullmatch(r"0\.1\.0-alpha\.[1-9][0-9]*", base["website_release"])
            or type(base["files"]) is not int or base["files"] < 1):
        raise ValueError("Invalid exact website release baseline")
    if not plan["enabled"]:
        if plan["adoption"] is not None or plan["candidate_tree_sha256"] is not None:
            raise ValueError("Disabled mode must not carry operative legal adoption")
    else:
        validate_adoption(plan["adoption"], plan)
        pin(plan["candidate_tree_sha256"], 64)
    return plan


def validate_adoption(adoption, plan, *, require_owner=True):
    if not isinstance(adoption, dict) or set(adoption) != {
            "owner_approved", "effective_date", "initial_publication", "first_publication_receipt_sha256", "scope",
            "covered_version", "covered_build", "app_release", "app_revision",
            "approved_draft_sha256", "owner_facts_sha256"}:
        raise ValueError("Exact adoption record required")
    if type(adoption["owner_approved"]) is not bool or (require_owner and not adoption["owner_approved"]):
        raise ValueError("Owner-approved wording required for operative text")
    if type(adoption["initial_publication"]) is not bool:
        raise ValueError("Initial publication must be explicitly distinguished")
    if adoption["initial_publication"]:
        if adoption["first_publication_receipt_sha256"] is not None:
            raise ValueError("Do not claim prior publication before first deploy")
    else:
        pin(adoption["first_publication_receipt_sha256"], 64)
    try:
        if date.fromisoformat(adoption["effective_date"]).isoformat() != adoption["effective_date"]:
            raise ValueError("Invalid effective date")
    except (TypeError, ValueError):
        raise ValueError("An actual ISO effective date is required") from None
    pin(adoption["app_revision"], 40)
    if not isinstance(adoption["app_release"], str) or not re.fullmatch(
            r"v0\.1\.0-alpha\.[1-9][0-9]*", adoption["app_release"]):
        raise ValueError("Exact reviewed source release tag required")
    if adoption["scope"] == "prospective-apple-source":
        if adoption["covered_version"] is not None or adoption["covered_build"] is not None:
            raise ValueError("Prospective Apple source must not claim a public version/build")
        facts = json.loads(source_bytes(FACTS))
        if adoption["app_revision"] != facts["sourceAuditAppRevision"] or adoption["app_release"] != facts["sourceAuditAppRelease"]:
            raise ValueError("Prospective scope must pin the exact reviewed ordinary source; re-audit for a later release")
    elif adoption["scope"] == "specific-public-apple-version":
        if (not isinstance(adoption["covered_version"], str)
                or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", adoption["covered_version"])
                or type(adoption["covered_build"]) is not int or adoption["covered_build"] < 1):
            raise ValueError("Specific public version requires exact marketing version and build")
    else:
        raise ValueError("Unknown policy scope")
    for key in ("approved_draft_sha256", "owner_facts_sha256"):
        if adoption[key] != plan[key]:
            raise ValueError("Adoption does not bind exact reviewed text")
    if not adoption["initial_publication"]:
        validate_first_publication(adoption, plan)
    return adoption


def validate_first_publication(adoption, plan):
    """Bind subsequent ordinary rebuilds to actual first public readback."""
    raw = source_bytes(FIRST_PUBLICATION)
    if digest(raw) != adoption["first_publication_receipt_sha256"]:
        raise ValueError("First-publication receipt differs from exact admitted pin")
    r = json.loads(raw)
    if r.get("schema") != 1 or r.get("status") != "ACTUAL_APPLE_POLICY_SUPPORT_FIRST_PUBLICATION_VERIFIED":
        raise ValueError("Actual first-publication receipt required")
    if r.get("adoption") != {**adoption, "initial_publication": True, "first_publication_receipt_sha256": None}:
        raise ValueError("Receipt must bind the original policy wording/scope/effective date")
    pin(r.get("website_source"), 40)
    pin(r.get("apple_proof_sha256"), 64)
    for key in ("pages_run", "pages_attempt", "deploy_job", "apple_proof_artifact_id", "apple_pages_artifact_id"):
        if type(r.get(key)) is not int or r[key] < 1:
            raise ValueError("Actual public run/job/artifact identity required")
    if r["apple_proof_artifact_id"] == r["apple_pages_artifact_id"]:
        raise ValueError("Separate actual proof and Pages artifact required")
    try:
        deployed = datetime.fromisoformat(r["deploy_completed_at"].replace("Z", "+00:00"))
        readback = datetime.fromisoformat(r["readback_utc"].replace("Z", "+00:00"))
        if (deployed.utcoffset() != timezone.utc.utcoffset(deployed)
                or readback.utcoffset() != timezone.utc.utcoffset(readback)
                or deployed.date().isoformat() != adoption["effective_date"] or readback < deployed):
            raise ValueError("First deployment/readback dates do not match adoption")
    except (KeyError, AttributeError, TypeError, ValueError):
        raise ValueError("Actual UTC first-publication and later readback required") from None
    count = plan["base"]["files"]
    if (r.get("base_tree_sha256") != plan["base"]["tree_sha256"]
            or r.get("candidate_tree_sha256") != plan["candidate_tree_sha256"]
            or r.get("base_files") != count or r.get("candidate_files") != count + 8
            or r.get("unchanged_base_files") != count - 4 or r.get("chinese_root_status") != 404):
        raise ValueError("Receipt must bind exact initial four-locale/Apple tree and no Chinese admission")
    added = r.get("added_pages", {})
    changed = r.get("modified_existing_files", {})
    expected_added = {route(locale, kind).as_posix() for locale in PREFIX for kind in KINDS}
    expected_changed = {install_path(locale).as_posix() for locale in PREFIX}
    untouched = {
        ((Path(prefix) if prefix else Path()) / name / "index.html").as_posix()
        for prefix in PREFIX.values() for name in ("privacy", "get-involved")
    }
    if set(added) != expected_added or set(changed) != expected_changed:
        raise ValueError("Exactly eight Apple pages and four installer navigation paths required")
    public = r.get("public_readback", {})
    if set(public) != expected_added | expected_changed | untouched:
        raise ValueError("Complete exact Apple/installer/unchanged-route public readback required")
    expected = added | changed
    for name, row in public.items():
        if (set(row) != {"route", "status", "sha256"} or row["status"] != 200
                or row["route"] != "/" + name.removesuffix("index.html")):
            raise ValueError("Invalid public route readback")
        pin(row["sha256"], 64)
        if name in expected and row["sha256"] != expected[name]:
            raise ValueError("Public Apple/installer route differs from admitted proof")
    return r


def documents(plan, adoption=None):
    """Exact reviewed original paragraphs plus distinct factual additions.

    Shared Markdown supports exact App/website text projection. A private
    draft deliberately carries no effective date or public version claim.
    """
    raw, facts = load_copy(plan)
    docs = {}
    for locale, original in raw.items():
        f = facts[locale]
        if adoption is None:
            status = f["pending"]
        else:
            status = f'**{f["effective"]}:** {adoption["effective_date"]}. '
            if adoption["scope"] == "prospective-apple-source":
                status += (f'**{f["sourceReviewed"]}:** {adoption["app_release"]} '
                           f'({adoption["app_revision"]}). {f["sourceQualifier"]}')
            else:
                status += f'**{f["covered"]}:** {adoption["covered_version"]} ({f["build"]} {adoption["covered_build"]}).'
        for kind in KINDS:
            parts = original[kind].rstrip("\n").split("\n\n")
            parts[1:1] = [f["scope"], status]
            if kind == "privacy":
                # Original last paragraph remains the review-approved policy update text.
                parts[-1:-1] = [f["publisher"], f["logs"], f["reminders"]]
            else:
                parts.extend([f["supportPublisher"], f["recordingLanguage"]])
            docs[(locale, kind)] = "\n\n".join(parts) + "\n"
    return docs


def render_page(locale, kind, markdown, original, facts, *, public=False):
    current = route(locale, kind)
    prefix = Path(PREFIX[locale]) if PREFIX[locale] else Path()

    def rel(target):
        return html.escape(posixpath.relpath(target.as_posix(), current.parent.as_posix()))

    def anchor(target, label):
        return f'<a href="{rel(target)}">{html.escape(label)}</a>'

    locale_nav = " ".join(
        f'<a href="{rel(route(other, kind))}" hreflang="{other}" lang="{other}"'
        + (' aria-current="page"' if other == locale else '') + f'>{LANGUAGE[other]}</a>'
        for other in PREFIX
    )
    if not public:
        robots = '<meta name="robots" content="noindex,nofollow,noarchive">'
        notice = f'<aside role="note">{html.escape(NOTICE[locale])}</aside>'
    else:
        # Match the current existing four-locale indexing policy; no availability claim.
        robots = ('<meta name="robots" content="noindex,nofollow,noarchive">'
                  if locale in ("es", "pt-BR") else "")
        notice = ""
    sibling = "support" if kind == "privacy" else "privacy"
    title = original["title" if kind == "privacy" else "supportTitle"]
    sibling_title = original["supportTitle" if sibling == "support" else "title"]
    links = " ".join((
        anchor(route(locale, sibling), sibling_title),
        anchor(prefix / "native-apps/index.html", INSTALL_LABEL[locale]),
        f'<a href="{rel(prefix / "get-involved/index.html")}#feedback">{html.escape(facts["feedback"])}</a>',
    ))
    return f"""<!doctype html>
<html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{robots}<title>{html.escape(title)} — OCF</title>
<link rel="icon" href="{rel(Path("assets/branding/ocf-app-icon-32.png"))}" type="image/png" sizes="32x32">
<style>
:root{{color-scheme:dark}}body{{font:1.08rem/1.7 system-ui,sans-serif;max-width:48rem;margin:auto;padding:1rem;background:#081024;color:#edf6ff}}
a{{color:#8addf3;overflow-wrap:anywhere;text-underline-offset:.15em}}header,footer{{padding:1rem 0;border-bottom:1px solid #40546a}}
footer{{border-bottom:0;border-top:1px solid #40546a;margin-top:2rem}}nav{{display:flex;flex-wrap:wrap;gap:.7rem 1rem}}nav a{{padding:.3rem 0}}
a[aria-current="page"]{{font-weight:700}}aside{{padding:1rem;background:#32281a;color:#ffe7b8;border:1px solid #f2c26b;margin:1rem 0}}
main p{{overflow-wrap:anywhere}}h1,h2{{line-height:1.25;overflow-wrap:anywhere}}h2{{font-size:1.35rem}}a:focus-visible{{outline:3px solid #f2c26b;outline-offset:3px}}
</style></head><body>
<header>{anchor(prefix / "index.html", facts["home"])}<nav aria-label="{LANGUAGE_LABEL[locale]}">{locale_nav}</nav></header>
{notice}<main id="main">{body(markdown)}</main><footer><nav aria-label="{html.escape(facts["nav"])}">{links}</nav></footer>
</body></html>
""".encode("utf-8")


def navigation(source, original, facts):
    if source.count(ANCHOR) != 1 or NAV_ID in source:
        raise ValueError("Existing native apps page shape changed")
    block = (f'<section id="apple-app-support-privacy" aria-labelledby="apple-app-support-privacy-heading">'
             f'<h2 id="apple-app-support-privacy-heading">{html.escape(facts["nav"])}</h2><ul>'
             f'<li><a href="../apple-support/index.html">{html.escape(original["supportTitle"])}</a></li>'
             f'<li><a href="../apple-privacy/index.html">{html.escape(original["title"])}</a></li>'
             '</ul></section>').encode("utf-8")
    return source.replace(ANCHOR, block + ANCHOR, 1)


def check_baseline(plan, baseline, proof):
    before = inventory(baseline)
    # The current normal same-run French plan, not the historical review
    # site's installer release, is authoritative for the input artifact.
    # This lets later ordinary installer updates keep the approved Apple
    # policy/date/source pin unchanged while still enforcing exact bytes.
    accepted_fr = json.loads(FR_PLAN.read_text(encoding="utf-8"))
    if (accepted_fr.get("enabled") is not True
            or proof.get("scope") != "non-deploying French exact-tree rehearsal"
            or proof.get("baseline_tree_sha256") != accepted_fr.get("baseline_tree_sha256")
            or proof.get("candidate_tree_sha256") != accepted_fr.get("candidate_tree_sha256")
            or proof.get("candidate_tree_sha256") != fingerprint(before)
            or proof.get("total_files") != len(before)):
        raise ValueError("Need exact same-run verified four-locale base")
    for locale in PREFIX:
        prefix = Path(PREFIX[locale]) if PREFIX[locale] else Path()
        must_exist = [prefix / "index.html", prefix / "get-involved/index.html", install_path(locale),
                      prefix / "privacy/index.html", Path("assets/branding/ocf-app-icon-32.png")]
        if any(p.as_posix() not in before for p in must_exist):
            raise ValueError("Incomplete existing locale")
        if any(route(locale, kind).as_posix() in before for kind in KINDS):
            raise ValueError("Unexpected existing Apple route")
    return before


def overlay(plan, baseline, proof, *, adoption=None):
    """Compute changed/new HTML bytes; hash but do not copy or decode existing media."""
    validate_plan(plan)
    before = check_baseline(plan, baseline, proof)
    if adoption is not None:
        validate_adoption(adoption, plan, require_owner=False)
    original, facts = load_copy(plan)
    docs = documents(plan, adoption)
    changed = {}
    for locale in PREFIX:
        name = install_path(locale)
        changed[name.as_posix()] = navigation((baseline / name).read_bytes(), original[locale], facts[locale])
        for kind in KINDS:
            name = route(locale, kind).as_posix()
            changed[name] = render_page(locale, kind, docs[(locale, kind)], original[locale], facts[locale],
                                        public=adoption is not None)
    hashes = {name: digest(data) for name, data in changed.items()}
    modified = set(hashes) & set(before)
    added = set(hashes) - set(before)
    if (modified != {install_path(locale).as_posix() for locale in PREFIX}
            or added != {route(locale, kind).as_posix() for locale in PREFIX for kind in KINDS}):
        raise ValueError("Unexpected Apple overlay path scope")
    combined = before | hashes
    receipt = {
        "status": "PRIVATE_REVIEW_NOT_DEPLOYABLE" if adoption is None else "EXACT_PUBLIC_SHAPED_CANDIDATE",
        "production_authorized": False,
        "adoption": adoption,
        "owner_facts_sha256": plan["owner_facts_sha256"],
        "approved_draft_sha256": plan["approved_draft_sha256"],
        "base_tree_sha256": fingerprint(before),
        "base_files": len(before),
        "unchanged_base_files": len(before) - len(modified),
        "modified_existing_files": {name: hashes[name] for name in sorted(modified)},
        "added_pages": {name: hashes[name] for name in sorted(added)},
        "overlay_tree_sha256": fingerprint(hashes),
        "candidate_tree_sha256": fingerprint(combined),
        "candidate_files": len(combined),
        "documents": {f"{locale}/{kind}.md": digest(doc.encode("utf-8")) for (locale, kind), doc in docs.items()},
    }
    return changed, docs, receipt


def review(plan, baseline, proof, output, *, adoption=None):
    output = output.resolve()
    if output.exists() or output.is_relative_to(ROOT) or output.is_relative_to(baseline):
        raise ValueError("Use independent fresh local review output")
    changed, docs, receipt = overlay(plan, baseline, proof, adoption=adoption)
    for name, data in changed.items():
        dest = output / "overlay" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    for (locale, kind), doc in docs.items():
        dest = output / "documents" / locale / f"{kind}.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(doc.encode("utf-8"))
    (output / "receipt.json").write_bytes((json.dumps(receipt, sort_keys=True, indent=2) + "\n").encode())
    return receipt


def apply(plan, baseline, proof):
    """Apply to the normal pipeline's disposable exact Pages staging directory.

    A disabled config leaves every byte untouched. Enabled requires exact
    owner-approved legal adoption and independent expected final tree pin.
    This function grants no deploy or Store permissions.
    """
    validate_plan(plan)
    before = check_baseline(plan, baseline, proof)
    if not plan["enabled"]:
        load_copy(plan)
        return {"enabled": False, "tree_sha256": fingerprint(before), "files": len(before)}
    if baseline.resolve().is_relative_to(ROOT):
        raise ValueError("Never write source checkout")
    if plan["adoption"]["initial_publication"] and plan["adoption"]["effective_date"] != datetime.now(timezone.utc).date().isoformat():
        raise ValueError("Initial publication effective date must match actual UTC deployment date")
    changed, _, receipt = overlay(plan, baseline, proof, adoption=plan["adoption"])
    if plan["adoption"]["initial_publication"] and receipt["candidate_tree_sha256"] != plan["candidate_tree_sha256"]:
        raise ValueError("Initial public candidate differs from independently reviewed exact output")
    expected = before | {name: digest(data) for name, data in changed.items()}
    for name, data in changed.items():
        dest = baseline / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    final = inventory(baseline)
    if final != expected or fingerprint(final) != receipt["candidate_tree_sha256"] or len(final) != receipt["candidate_files"]:
        raise ValueError("Final artifact differs from exact current-base transform; do not deploy")
    receipt["production_authorized"] = True
    return receipt


def read_plan(path):
    return validate_plan(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("plan", "review", "candidate", "apply"))
    p.add_argument("baseline", type=Path, nargs="?")
    p.add_argument("proof", type=Path, nargs="?")
    p.add_argument("--output", type=Path)
    p.add_argument("--plan", type=Path, default=PLAN)
    p.add_argument("--adoption", type=Path)
    args = p.parse_args()
    plan = read_plan(args.plan)
    if args.mode == "plan":
        if any(value is not None for value in (args.baseline, args.proof, args.output, args.adoption)):
            p.error("plan takes only --plan")
        load_copy(plan)
        print(f'enabled={str(plan["enabled"]).lower()}')
        if plan["enabled"]:
            print(f'app-release={plan["adoption"]["app_release"]}')
            print(f'app-revision={plan["adoption"]["app_revision"]}')
            print(f'effective-date={plan["adoption"]["effective_date"]}')
            print(f'initial-publication={str(plan["adoption"]["initial_publication"]).lower()}')
        raise SystemExit(0)
    if args.baseline is None or args.proof is None:
        p.error("review/candidate/apply require the actual baseline and proof")
    proof = json.loads(args.proof.read_text(encoding="utf-8"))
    if args.mode in ("review", "candidate"):
        if args.output is None:
            p.error("review/candidate requires a fresh --output")
        if (args.mode == "candidate") != (args.adoption is not None):
            p.error("candidate requires an explicit prospective/adopted --adoption record; review forbids it")
        adoption = json.loads(args.adoption.read_text(encoding="utf-8")) if args.adoption else None
        receipt = review(plan, args.baseline.resolve(), proof, args.output, adoption=adoption)
    else:
        if args.output is not None or args.adoption is not None:
            p.error("apply only uses exact reviewed enabled plan and verified staging directory")
        receipt = apply(plan, args.baseline.resolve(), proof)
    print(json.dumps(receipt, sort_keys=True, indent=2))
