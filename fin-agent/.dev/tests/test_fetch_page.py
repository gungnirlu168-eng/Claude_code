"""Offline interface tests for fetch_page.py and the skills that depend on it."""
import os
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(REPO, "fin-agent", "scripts"), os.path.join(REPO, "fin-baban-sell", "scripts")]

import fetch_page  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\nsynthetic"


class FakeHeaders:
    def get_content_charset(self):
        return None

    def get_content_type(self):
        return "image/png"


class FakeResponse:
    headers = FakeHeaders()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, limit):
        return PNG

    def geturl(self):
        return "https://stocks.ddns.net/x"


class FakeOpener:
    def open(self, request, timeout):
        return FakeResponse()


class InterfaceTest(unittest.TestCase):
    def test_return_shapes(self):
        with mock.patch.object(fetch_page, "validate", return_value="stocks.ddns.net"), \
                mock.patch.object(fetch_page, "build_opener", return_value=FakeOpener()):
            url = "https://stocks.ddns.net/x"
            self.assertEqual(fetch_page.fetch(url), ("stocks.ddns.net", PNG, "utf-8"))
            self.assertEqual(fetch_page.fetch_typed(url), ("stocks.ddns.net", PNG, "utf-8", "image/png"))
        self.assertEqual(fetch_page.send(FakeOpener(), None), ("https://stocks.ddns.net/x", PNG, "utf-8"))

    def test_url_guard(self):
        for url in ("https://example.com/", "http://stocks.ddns.net/", "https://stocks.ddns.net/?x=1",
                    "https://u@stocks.ddns.net/", "https://stocks.ddns.net:8443/"):
            with self.subTest(url=url), self.assertRaises(fetch_page.Rejected):
                fetch_page.check_url(url)

    def test_image_detection(self):
        self.assertEqual(fetch_page.image_extension("image/png", PNG), ".png")
        self.assertIsNone(fetch_page.image_extension("text/html", b"<html>"))
        with self.assertRaises(fetch_page.Rejected):
            fetch_page.image_extension("image/png", b"<html>")

    def test_dependent_skill_imports(self):
        if not os.path.isfile(os.path.join(REPO, "fin-baban-sell", "scripts", "collect_posts.py")):
            self.skipTest("fin-baban-sell not present")
        import collect_posts
        self.assertIs(collect_posts.fp, fetch_page)


if __name__ == "__main__":
    unittest.main()
