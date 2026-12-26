"""Guard the English Pages baseline from draft or scaffold locale exposure."""
from html.parser import HTMLParser
import json
import posixpath
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

REGISTRY = Path(__file__).resolve().parents[1] / "docs/localization/website-locales.json"
PRIVATE_PREVIEW_ROUTE = "__locale-preview"
PRIVATE_PREVIEW_MARKER = "ocf-private-locale-preview"


class _LanguageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.alternates = []
        self.private_preview = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "meta" and (values.get("name") or "").casefold() == PRIVATE_PREVIEW_MARKER:
            self.private_preview = True
        # A download's language can differ: this gate is for page alternates.
        if tag == "link" and "alternate" in (values.get("rel") or "").lower().split():
            code = values.get("hreflang")
            if code:
                self.alternates.append((code, values.get("href")))


def _language_tag(s):
    return s.strip().replace("_", "-").casefold()


def validate_website_locale_publication(site_root, registry_path=REGISTRY):
    plan = json.loads(registry_path.read_text(encoding="utf-8"))
    if plan["sourceLocale"] != "en-US" or any(
        row["status"] != ("source" if row["tag"] == "en-US" else "planned")
        for row in plan["locales"]
    ):
        raise ValueError("Update English-only publication gate before promoting any website language")
    families = {
        _language_tag(row["tag"]).split("-", 1)[0]
        for row in plan["locales"] if row["status"] == "planned"
    }

    def draft_url(url):
        path = unquote(urlsplit(url).path)
        segment = posixpath.normpath("/" + path.lstrip("/")).lstrip("/").split("/", 1)[0]
        return segment.casefold() == PRIVATE_PREVIEW_ROUTE or _language_tag(segment).split("-", 1)[0] in families

    def check_alternate(code, href=None):
        if _language_tag(code) not in {"en", "en-us", "x-default"}:
            raise ValueError(f"Unapproved website alternate locale: {code}")
        if href and draft_url(href):
            raise ValueError(f"Website alternate resolves into a draft locale: {href}")

    for child in Path(site_root).iterdir():
        if draft_url("/" + child.name):
            raise ValueError(f"Draft locale appears in rendered website: {child.name}")
    for page in Path(site_root).rglob("*.html"):
        tags = _LanguageLinks()
        tags.feed(page.read_text(encoding="utf-8"))
        if tags.private_preview:
            raise ValueError(f"Private locale preview appears in rendered website: {page.name}")
        for code, href in tags.alternates:
            check_alternate(code, urljoin("/" + page.relative_to(site_root).as_posix(), href) if href else None)
    sitemap = Path(site_root) / "sitemap.xml"
    if sitemap.is_file():
        try:
            nodes = ET.parse(sitemap).iter()
            for node in nodes:
                if node.tag.rsplit("}", 1)[-1] == "loc" and draft_url(node.text or ""):
                    raise ValueError(f"Sitemap exposes draft locale: {node.text}")
                if "hreflang" in node.attrib:
                    check_alternate(node.attrib["hreflang"], node.attrib.get("href"))
        except ET.ParseError as error:
            raise ValueError(f"Invalid sitemap XML: {error}") from error
