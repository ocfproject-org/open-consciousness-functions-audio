"""Validate explicit locale equivalents in a non-deploying Pages rehearsal.

Production still calls the English-only gate. This validator may only be
used against isolated candidates; it does not grant publication approval.
"""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

from validate_website_locale_publication import (
    REGISTRY, _language_tag, validate_website_locale_publication,
)

ORIGIN = "https://ocfproject.org"
SUPPORTED = {"es", "pt-br"}
PATH = re.compile(r"/(?:[a-z0-9-]+/)*")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.lang = None
        self.canonical = []
        self.alternates = []
        self.private = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang")
        if "data-ocf-private-preview" in values:
            self.private = True
        rel = (values.get("rel") or "").lower().split()
        if tag == "link" and "canonical" in rel:
            self.canonical.append(values.get("href"))
        if tag == "link" and "alternate" in rel and "hreflang" in values:
            self.alternates.append((values.get("hreflang"), values.get("href")))


def _target(href, here):
    if not isinstance(href, str) or not href:
        raise ValueError("Missing locale link")
    url = urlsplit(urljoin(ORIGIN + here, href))
    if (url.scheme != "https" or url.netloc != "ocfproject.org" or
            url.query or url.fragment or not PATH.fullmatch(url.path)):
        raise ValueError(f"Noncanonical locale link: {href}")
    return url.path


def _page_route(path, root):
    name = path.relative_to(root).as_posix()
    return "/" + name[:-len("index.html")] if path.name == "index.html" else "/" + name


def rehearse_website_locale_publication(site_root, equivalents, registry_path=REGISTRY):
    """Verify explicit {locale: {translated route: English route}} pairs."""
    root = Path(site_root)
    registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))
    rows = {_language_tag(row["tag"]): row["status"] for row in registry["locales"]}
    if (registry["sourceLocale"] != "en-US" or rows.get("en-us") != "source" or
            len(rows) != len(registry["locales"]) or any(
                status != ("source" if code == "en-us" else
                           "published" if code in equivalents else "planned")
                for code, status in rows.items()
            )):
        raise ValueError("Registry does not match rehearsed locale allowlist")
    if set(equivalents) - (SUPPORTED & set(rows)):
        raise ValueError("Locale is not in the finite rehearsal policy")
    for child in root.iterdir():
        if child.name.casefold().startswith("_preview") or child.is_symlink():
            raise ValueError("Private preview or linked input is not publishable")
    pages = {}
    for path in root.rglob("*.html"):
        if path.is_symlink() or any(
            part.casefold().startswith("_preview")
            for part in path.relative_to(root).parts
        ):
            raise ValueError("Private preview or linked input is not publishable")
        route = _page_route(path, root)
        pages[route] = Page(path)
        if pages[route].private:
            raise ValueError("Private marker is not publishable")
    if not equivalents:
        validate_website_locale_publication(root, Path(registry_path))
        return
    languages = {code.split("-", 1)[0] for code in rows if code != "en-us"}
    allowed_routes = {}
    pairs = {}
    for code, mapping in equivalents.items():
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError("Published locale has no approved pages")
        for translated, english in mapping.items():
            if (not PATH.fullmatch(translated) or not PATH.fullmatch(english) or
                    not translated.startswith(f"/{code}/") or
                    english.split("/")[1].split("-")[0] in languages or
                    translated not in pages or english not in pages):
                raise ValueError(f"Missing or invalid equivalent: {translated}")
            if translated in allowed_routes or code in pairs.get(english, {}):
                raise ValueError(f"Duplicate locale equivalent: {translated}")
            allowed_routes[translated] = code
            pairs.setdefault(english, {})[code] = translated
            pairs[translated] = {"en-us": english}

    def validate_route(route):
        if route not in allowed_routes and (
            _language_tag(route.split("/")[1]).split("-")[0] in languages
        ):
            raise ValueError(f"Unapproved locale route: {route}")

    for child in root.iterdir():
        family = _language_tag(child.name).split("-")[0]
        if family in languages and child.name not in equivalents:
            raise ValueError(f"Unapproved locale directory: {child.name}")

    def alternates(route, entries, require_pairs=False):
        expected = pairs.get(route, {})
        seen = {}
        for label, href in entries:
            code = _language_tag(label or "")
            code = "en-us" if code == "en" else code
            dest = _target(href, route)
            validate_route(dest)
            if code in seen:
                raise ValueError(f"Duplicate alternate for {route}: {code}")
            seen[code] = dest
            if code in {"x-default", "en-us"} and code not in expected:
                if dest in allowed_routes:
                    raise ValueError("English alternate targets a translated page")
            elif code == allowed_routes.get(route) and dest == route:
                pass
            elif expected.get(code) != dest:
                raise ValueError(f"Unapproved or wrong alternate for {route}: {code}")
        if require_pairs and any(seen.get(code) != path for code, path in expected.items()):
            raise ValueError(f"Missing reciprocal alternate for {route}")

    for route, page in pages.items():
        validate_route(route)
        if route in pairs:
            expected_lang = allowed_routes.get(route, "en-us")
            lang = _language_tag(page.lang or "")
            if not (lang == expected_lang or (expected_lang == "en-us" and lang == "en")):
                raise ValueError(f"Wrong document language at {route}")
            if page.canonical != [ORIGIN + route]:
                raise ValueError(f"Wrong canonical page at {route}")
        alternates(route, page.alternates, require_pairs=True)

    sitemap = root / "sitemap.xml"
    if sitemap.is_file():
        for node in ET.parse(sitemap).iter():
            if node.tag.rsplit("}", 1)[-1] != "url":
                continue
            parts = list(node)
            locs = [x.text for x in parts if x.tag.rsplit("}", 1)[-1] == "loc"]
            if len(locs) != 1:
                raise ValueError("Invalid sitemap locale entry")
            route = _target(locs[0], "/")
            validate_route(route)
            alternates(route, [(x.attrib["hreflang"], x.attrib.get("href"))
                               for x in parts if "hreflang" in x.attrib])
