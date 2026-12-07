"""Theme files avoid claims and names we've agreed not to publish (rules: copy_rules.py).

Runs without a preview, so it can check every pull request before merging
(.github/workflows/copy-rules.yml). It reads the copy stored in the theme:
template and settings JSON, the English locale, and text written into Liquid
files. Copy written in Shopify admin (pages, products) isn't in the repo; the
rendered-page check, test_copy.py, covers that.
"""
import json
import pathlib
import re
import unittest

from copy_rules import find_violations

THEME = pathlib.Path(__file__).resolve().parent.parent
JSON_FILES = ["templates/*.json", "sections/*.json", "config/settings_data.json", "locales/en.default.json"]
LIQUID_FILES = ["sections/*.liquid", "blocks/*.liquid", "snippets/*.liquid", "layout/*.liquid", "templates/*.liquid"]

_TAG_RE = re.compile(r"<[^>]+>")
_LIQUID_RE = re.compile(r"\{%-?\s*schema\s*-?%\}.*?\{%-?\s*endschema\s*-?%\}|\{%.*?%\}|\{\{.*?\}\}", re.S)


def _load_json(path):
    """Parse Shopify JSON, which allows a leading /* ... */ comment and whole-line // comments."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^\s*/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"^\s*//.*$", "", text, flags=re.M)
    return json.loads(text)


def _strings(value, where=""):
    """Yield (json_path, text) for every string value, skipping file references and URLs."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _strings(child, f"{where}.{key}" if where else key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _strings(child, f"{where}[{index}]")
    elif isinstance(value, str) and not value.startswith(("shopify://", "http://", "https://", "//")):
        yield where, _TAG_RE.sub(" ", value)


def _files(patterns):
    for pattern in patterns:
        yield from sorted(THEME.glob(pattern))


class CopyRulesSourceTests(unittest.TestCase):
    def test_json_copy(self):
        for path in _files(JSON_FILES):
            name = path.relative_to(THEME).as_posix()
            for where, text in _strings(_load_json(path)):
                for pattern, reason, found, context in find_violations(text):
                    with self.subTest(file=name, setting=where, rule=pattern):
                        self.fail(f"{name} → {where}: found {found!r} ({reason})\n  …{context}…")

    def test_liquid_copy(self):
        for path in _files(LIQUID_FILES):
            name = path.relative_to(THEME).as_posix()
            text = _TAG_RE.sub(" ", _LIQUID_RE.sub(" ", path.read_text(encoding="utf-8")))
            for pattern, reason, found, context in find_violations(text):
                with self.subTest(file=name, rule=pattern):
                    self.fail(f"{name}: found {found!r} ({reason})\n  …{context}…")


if __name__ == "__main__":
    unittest.main()
