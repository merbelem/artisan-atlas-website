"""Every key page loads and renders without Liquid errors."""
import unittest

from storefront import KEY_PAGES, get_page


class KeyPagesTests(unittest.TestCase):
    def test_key_pages_load(self):
        for path in KEY_PAGES:
            with self.subTest(page=path):
                status, _ = get_page(path)
                self.assertEqual(status, 200, f"{path} returned {status}")

    def test_no_liquid_errors(self):
        for path in KEY_PAGES:
            with self.subTest(page=path):
                _, html = get_page(path)
                self.assertNotIn("Liquid error", html, f"{path} shows a Liquid error")
                self.assertNotIn("Liquid syntax error", html, f"{path} shows a Liquid syntax error")


if __name__ == "__main__":
    unittest.main()
