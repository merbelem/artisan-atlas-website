"""Site copy avoids claims and names we've agreed not to publish.

Checks what visitors can read (text, alt text, meta descriptions), not URLs, so an
image filename doesn't trigger a failure. When a rule changes (for example, partner
contracts are signed and names may appear), update or remove its entry here.
"""
import re
import unittest

from storefront import KEY_PAGES, get_page, visible_text

# Pattern (case-insensitive) -> why it must not appear.
BANNED = {
    r"paris[- ]based": "The company is Artisan Atlas Ltd (UK); no Paris claim yet.",
    r"rue des ciseaux": "No Paris address until the French entity is confirmed.",
    r"open[- ]air": "The clay group now fires in a donated kiln, not in the open air.",
    r"smoke marks?": "The clay group no longer fires in the open air.",
    r"food[- ]safe": "Not confirmed for the clay pieces.",
    r"lead[- ]free": "Not confirmed for the clay pieces.",
    r"100\s?% wool": "Rugs are hand-woven wool on a cotton warp.",
    r"craft, culture,? (and )?care": "Generic slogan heading; use concrete, people-first wording.",
    r"\bmacrina\b": "No partner names until contracts are signed.",
    r"\bamalia\b": "No partner names until contracts are signed.",
    r"barro rojo": "No partner group names until contracts are signed.",
    r"artesan[ií]as del valle": "No workshop names until contracts are signed.",
    r"\bisabel\b": "The weaver appears in photos, but never by name.",
    r"tlapazola|san marcos": "No village names: say Oaxaca, Mexico, or 'a village in Oaxaca'.",
    r"teotitl[aá]n|del valle": "No village names: say Oaxaca, Mexico, or 'a village in Oaxaca'.",
}


class CopyRulesTests(unittest.TestCase):
    def test_no_banned_claims_or_names(self):
        for path in KEY_PAGES:
            _, html = get_page(path)
            text = visible_text(html)
            for pattern, reason in BANNED.items():
                with self.subTest(page=path, rule=pattern):
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        start = max(match.start() - 60, 0)
                        context = text[start:match.end() + 60]
                        self.fail(f"{path}: found {match.group(0)!r} ({reason})\n  …{context}…")


if __name__ == "__main__":
    unittest.main()
