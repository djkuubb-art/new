"""HTTP integration checks for `wrangler pages dev`; no external URLs are fetched."""

import argparse
import hashlib
import json
import unittest
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
IMAGE = "https://realmeetclub.com/social-preview-20261214.jpg"
PREVIEW_IMAGE_SHA256 = "c3b54d4c68dbe7a83e4630f66183d38088efbb8ae0b797890706438d0d2472fe"
IMAGE_SHA256 = "bc25c7e317ee399aa15f1f5a0d6212326a05c7e8886b422d61a42e71ddb184d5"
MARKETS = {
    "uk": ("en-GB", "en_GB"), "gb": ("en-GB", "en_GB"),
    "ie": ("en-IE", "en_IE"), "au": ("en-AU", "en_AU"),
    "nz": ("en-NZ", "en_NZ"), "us": ("en-US", "en_US"),
    "ca": ("en-CA", "en_CA"), "sg": ("en-SG", "en_SG"),
    "de": ("de", "de_DE"), "at": ("de", "de_AT"), "ch": ("de", "de_CH"),
    "nl": ("nl", "nl_NL"), "be": ("nl", "nl_BE"), "fr": ("fr", "fr_FR"),
    "it": ("it", "it_IT"), "es": ("es", "es_ES"), "pt": ("pt", "pt_PT"),
    "pl": ("pl", "pl_PL"), "se": ("sv", "sv_SE"), "no": ("no", "nb_NO"),
    "dk": ("da", "da_DK"), "fi": ("fi", "fi_FI"), "gr": ("el", "el_GR"),
    "cy": ("el", "el_CY"), "hr": ("hr", "hr_HR"), "si": ("sl", "sl_SI"),
    "sk": ("sk", "sk_SK"), "cz": ("cs", "cs_CZ"), "hu": ("hu", "hu_HU"),
    "bg": ("bg", "bg_BG"), "ro": ("ro", "ro_RO"), "ee": ("et", "et_EE"),
    "lt": ("lt", "lt_LT"), "lv": ("lv", "lv_LV"), "ua": ("uk", "uk_UA"),
    "il": ("he", "he_IL"),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Head(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.meta = defaultdict(list)
        self.canonical = []
        self.html = {}
        self.titles = []
        self.in_title = False
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == "html":
            self.html = attributes
        elif tag == "meta":
            key = attributes.get("property", attributes.get("name"))
            self.meta[key].append(attributes.get("content"))
        elif tag == "link" and attributes.get("rel") == "canonical":
            self.canonical.append(attributes.get("href"))
        elif tag == "title":
            self.in_title = True
            self.titles.append("")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data


class SocialPreviewTests(unittest.TestCase):
    base_url = "http://127.0.0.1:8793"

    @classmethod
    def setUpClass(cls):
        cls.opener = build_opener(NoRedirect())
        cls.source_body = (ROOT / "index.html").read_text().split("<body>", 1)[1]

    def get(self, path, host=None, method="GET"):
        headers = {"User-Agent": "facebookexternalhit/1.1"}
        if host:
            headers["Host"] = host
        request = Request(self.base_url + path, headers=headers, method=method)
        try:
            response = self.opener.open(request, timeout=15)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.headers, response.read()

    def assert_preview(self, path, market, title, host=None):
        status, headers, body = self.get(path, host)
        self.assertEqual(status, 200, path)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn("no-store", headers["Cache-Control"])
        html = body.decode("utf-8")
        parsed = Head(html)
        origin = urlsplit(self.base_url)
        canonical = f"{origin.scheme}://{host or origin.netloc}{urlsplit(path).path}"
        self.assertEqual(parsed.canonical, [canonical], path)
        self.assertEqual(parsed.titles, [title], path)
        self.assertEqual(parsed.html.get("lang"), MARKETS[market][0])
        self.assertEqual(parsed.html.get("dir"), "rtl" if market == "il" else "ltr")
        for key in ["description", "og:title", "og:description", "twitter:title", "twitter:description"]:
            self.assertEqual(parsed.meta[key], [title], (path, key))
        self.assertEqual(parsed.meta["og:url"], [canonical])
        self.assertEqual(parsed.meta["og:locale"], [MARKETS[market][1]])
        for key in ["og:image", "og:image:secure_url", "twitter:image"]:
            self.assertEqual(parsed.meta[key], [IMAGE])
        self.assertEqual(parsed.meta["og:image:type"], ["image/jpeg"])
        self.assertEqual(parsed.meta["og:image:width"], ["1280"])
        self.assertEqual(parsed.meta["og:image:height"], ["1920"])
        self.assertEqual(len(parsed.meta["og:image:alt"]), 1)
        self.assertTrue(parsed.meta["og:image:alt"][0])
        self.assertNotIn("maria", parsed.meta["og:image:alt"][0].lower())
        self.assertEqual(html.split("<body>", 1)[1], self.source_body)

    def test_all_country_paths_keep_legacy_previews(self):
        for market in MARKETS:
            legacy = f"/{market}/profile/maria{market}"
            status, _, body = self.get(legacy)
            self.assertEqual(status, 200)
            title = Head(body.decode("utf-8")).meta["og:title"][0]
            self.assertNotIn("RealMeetClub", title)
            for path in [legacy, f"/{market}", f"/{market}/", f"/{market}/hej-k7d2", f"/{market}/hello/nested"]:
                with self.subTest(path=path):
                    self.assert_preview(path, market, title)

    def test_exact_titles_and_escaped_path_on_rotated_hosts(self):
        cases = [
            ("flirt-messenger.com", "/pl/hej-%22%3E?src=comment&variant=2", "pl", "Kliknij żeby odebrać zaproszenie"),
            ("singlescorner.site", "/de/hallo-k7d2", "de", "Klicke, um die Einladung anzunehmen"),
            ("singlescorner.site", "/il/hello-k7d2", "il", "לחץ כדי לקבל את ההזמנה"),
        ]
        for host, path, market, title in cases:
            with self.subTest(host=host, path=path):
                self.assert_preview(path, market, title, host)

    def test_root_preview(self):
        for host in ["realmeetclub.com", "flirt-messenger.com", "singlescorner.site"]:
            with self.subTest(host=host):
                status, headers, body = self.get("/", host)
                self.assertEqual(status, 200)
                parsed = Head(body.decode("utf-8"))
                for key in ["og:image", "og:image:secure_url", "twitter:image"]:
                    self.assertEqual(parsed.meta[key], [IMAGE])
                self.assertEqual(parsed.meta["og:image:type"], ["image/jpeg"])
                self.assertEqual(parsed.meta["og:image:width"], ["1280"])
                self.assertEqual(parsed.meta["og:image:height"], ["1920"])
                self.assertEqual(body.decode("utf-8").split("<body>", 1)[1], self.source_body)

    def test_static_assets_apis_and_legacy_fallback(self):
        status, headers, body = self.get("/social-preview-20261214.jpg")
        self.assertEqual(status, 200)
        self.assertIn("image/jpeg", headers["Content-Type"])
        self.assertEqual(hashlib.sha256(body).hexdigest(), PREVIEW_IMAGE_SHA256)
        status, headers, body = self.get("/pobrane%20(1).jpg?v=20260921-maria4")
        self.assertEqual(status, 200)
        self.assertIn("image/jpeg", headers["Content-Type"])
        self.assertEqual(hashlib.sha256(body).hexdigest(), IMAGE_SHA256)
        status, headers, body = self.get("/market-links.js")
        self.assertEqual(status, 200)
        self.assertEqual(body, (ROOT / "market-links.js").read_bytes())
        status, headers, body = self.get("/api/geo")
        self.assertEqual(status, 200)
        self.assertIn("application/json", headers["Content-Type"])
        self.assertEqual(set(json.loads(body)), {"country", "city", "region"})
        status, headers, _ = self.get("/api/anna-image")
        self.assertEqual(status, 302)
        self.assertEqual(headers["Location"], "/anna.jpg?v=20260902-1")
        status, headers, _ = self.get("/xx/profile/legacy")
        self.assertEqual(status, 302)
        self.assertEqual(urlsplit(headers["Location"]).path, "/uk/post")
        status, headers, body = self.get("/pl/hej-k7d2", method="HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=SocialPreviewTests.base_url)
    arguments, remaining = parser.parse_known_args()
    SocialPreviewTests.base_url = arguments.base_url.rstrip("/")
    unittest.main(argv=[__file__, *remaining])
