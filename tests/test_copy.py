"""Rendered pages avoid claims and names we've agreed not to publish (rules: copy_rules.py).

Checks what visitors can read (text, alt text, meta descriptions), not URLs, so an
image filename doesn't trigger a failure. This also covers copy written in Shopify
admin, which test_copy_source.py can't see.
"""
import unittest

from copy_rules import find_violations
from storefront import KEY_PAGES, get_page, visible_text


class CopyRulesTests(unittest.TestCase):
    def test_no_banned_claims_or_names(self):
        for path in KEY_PAGES:
            _, html = get_page(path)
            for pattern, reason, found, context in find_violations(visible_text(html)):
                with self.subTest(page=path, rule=pattern):
                    self.fail(f"{path}: found {found!r} ({reason})\n  …{context}…")


if __name__ == "__main__":
    unittest.main()
