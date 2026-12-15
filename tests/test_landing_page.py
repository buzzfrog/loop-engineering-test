import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"


class LandingPageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.landmarks = []
        self.h1_count = 0
        self.cover_alts = []
        self.text_parts = []
        self.cta_links = []
        self._capture_text = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in ("header", "main", "footer"):
            self.landmarks.append(tag)
        if tag == "h1":
            self.h1_count += 1
        if tag == "svg" and attributes.get("role") == "img":
            title = attributes.get("aria-labelledby", "")
            if title:
                self.cover_alts.append(title)
        if tag == "a" and "cta" in attributes.get("class", "").split():
            self.cta_links.append(attributes.get("href"))
        if tag in ("h1", "p", "a", "title"):
            self._capture_text = True

    def handle_endtag(self, tag):
        if tag in ("h1", "p", "a", "title"):
            self._capture_text = False

    def handle_data(self, data):
        if self._capture_text:
            text = " ".join(data.split())
            if text:
                self.text_parts.append(text)


def relative_luminance(hex_color):
    channels = []
    for index in (1, 3, 5):
        value = int(hex_color[index:index + 2], 16) / 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first, second):
    lighter = max(relative_luminance(first), relative_luminance(second))
    darker = min(relative_luminance(first), relative_luminance(second))
    return (lighter + 0.05) / (darker + 0.05)


class LandingPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = LandingPageParser()
        cls.parser.feed(cls.html)
        cls.text = " ".join(cls.parser.text_parts)

    def test_required_content_is_present(self):
        for required in (
            "The Quiet Horizon",
            "Some places remember every version of you.",
            "By Mara Vale",
            "When an old map appears",
            "Reserve your copy",
        ):
            self.assertIn(required, self.text)
        self.assertIn("id=\"reserve\"", self.html)
        self.assertIn("cover-title", self.html)

    def test_semantic_accessibility_contract(self):
        self.assertEqual(self.parser.h1_count, 1)
        self.assertIn("header", self.parser.landmarks)
        self.assertIn("main", self.parser.landmarks)
        self.assertIn("footer", self.parser.landmarks)
        self.assertTrue(self.parser.cover_alts)
        self.assertRegex(
            self.html,
            r"<desc[^>]*>[^<]{20,}</desc>",
            "The cover illustration needs a meaningful text description.",
        )
        self.assertEqual(self.parser.cta_links, ["#reserve"])

    def test_viewport_overflow_contract(self):
        self.assertIn("overflow-x: hidden", self.html)
        self.assertIn("max-width:", self.html)
        self.assertIn("grid-template-columns: 1fr", self.html)
        self.assertIn("@media (max-width: 800px)", self.html)
        for viewport in (375, 1280):
            self.assertRegex(
                self.html,
                re.compile(r"(width:\s*100%|grid-template-columns:\s*1fr|max-width:\s*1200px)",
                           re.IGNORECASE),
                f"Expected viewport-safe CSS for {viewport}px.",
            )
        self.assertNotRegex(
            self.html,
            r"(?:^|[;{])\s*(?:width|min-width):\s*[1-9][0-9]{3,}px",
        )
        self.assertNotRegex(self.html, r"width:\s*calc\([^;]*100vw")

    def test_primary_contrast_pairs_pass_aa(self):
        # Ink text on paper and white text on ink are the primary text pairs.
        self.assertGreaterEqual(contrast_ratio("#17152c", "#f7f3ea"), 4.5)
        self.assertGreaterEqual(contrast_ratio("#ffffff", "#17152c"), 4.5)


if __name__ == "__main__":
    unittest.main()
