"""Claims and names we've agreed not to publish, shared by both copy checks.

- test_copy.py checks the rendered pages (live site or a preview).
- test_copy_source.py checks the theme files themselves, on every pull request.

When a rule changes (for example, partner contracts are signed and names may
appear), update or remove its entry here; both checks follow.
"""
import re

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


def find_violations(text):
    """Yield (pattern, reason, matched_text, context) for each rule broken in text (first match only)."""
    for pattern, reason in BANNED.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start = max(match.start() - 60, 0)
            yield pattern, reason, match.group(0), text[start:match.end() + 60]
