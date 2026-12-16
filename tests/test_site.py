"""Offline checks for a static host with no directory listing or redirects."""

import json
import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / "site.config.json").read_bytes())["site_url"]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.canonical = []
        self.alternates = []
        self.html = path.read_text(encoding="utf-8")
        self.feed(self.html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])
        if attrs.get("rel") == "canonical":
            self.canonical.append(attrs["href"])
        if "hreflang" in attrs:
            self.alternates.append(attrs["href"])


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {path.relative_to(ROOT).as_posix(): Page(path)
                     for folder in (ROOT, ROOT / "zh", ROOT / "spec")
                     for path in folder.glob("*.html")}

    def test_landing_pages_render_markdown_after_walkthrough(self):
        for name in ("index.html", "zh/index.html"):
            html = self.pages[name].html
            self.assertIn("joint_values[2]", html)
            self.assertIn("<table>", html)
            self.assertIn("<h2>", html)
            self.assertNotIn("\n## ", html)

    def test_internal_links_and_fragments_resolve(self):
        prefix = SITE or "https://example.invalid/OHIS/"
        for name, page in self.pages.items():
            for link in page.links:
                url = urljoin(prefix + name, link)
                if not url.startswith(prefix):
                    continue
                target = urlsplit(url.removeprefix(prefix))
                path = unquote(target.path)
                if not path or path.endswith("/"):
                    path += "index.html"
                self.assertTrue((ROOT / path).is_file(), (name, link))
                if target.fragment and path in self.pages:
                    self.assertIn(unquote(target.fragment), self.pages[path].ids, (name, link))

    def test_jsonld_and_canonical_urls(self):
        urls = []
        for name, page in self.pages.items():
            blocks = re.findall(r'<script type="application/ld\+json">(.+?)</script>', page.html, re.S)
            self.assertEqual(len(blocks), 1, name)
            article = json.loads(blocks[0])["@graph"][0]
            if SITE:
                expected = SITE + name.removesuffix("index.html")
                self.assertEqual(page.canonical, [expected])
                self.assertIn(expected, page.alternates)
                self.assertEqual(article["url"], expected)
                urls.append(expected)
        if SITE:
            sitemap = ET.parse(ROOT / "sitemap.xml")
            self.assertCountEqual(urls, [node.text for node in sitemap.findall(".//{*}loc")])
