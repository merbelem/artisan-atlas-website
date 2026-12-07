"""Shared helpers for the storefront checks: fetch pages once per run and parse them.

Which site is checked comes from environment variables (tests/run.sh sets them):
  SITE_URL          storefront base URL (default: the live site)
  PREVIEW_THEME_ID  optional theme id, to check an unpublished/dev theme
"""
import http.cookiejar
import os
import re
import urllib.error
import urllib.request
from html.parser import HTMLParser

BASE_URL = os.environ.get("SITE_URL", "https://theartisanatlas.com").rstrip("/")
PREVIEW_THEME_ID = os.environ.get("PREVIEW_THEME_ID", "")

# Pages every run checks. Add a page here when it goes live.
KEY_PAGES = ["/", "/pages/artisans", "/pages/studio", "/pages/work-with-us", "/pages/connect"]

# Pages whose hero section shows a video.
HERO_VIDEO_PAGES = ["/", "/pages/artisans", "/pages/studio", "/pages/work-with-us"]

_HEADERS = {"User-Agent": "Mozilla/5.0 (artisan-atlas-site-tests)"}
_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
_page_cache = {}


def page_url(path):
    url = BASE_URL + path
    if PREVIEW_THEME_ID:
        url += ("&" if "?" in url else "?") + "preview_theme_id=" + PREVIEW_THEME_ID
    return url


def get_page(path):
    """Return (status, html) for a storefront path. Each path is fetched once per run."""
    if path not in _page_cache:
        request = urllib.request.Request(page_url(path), headers=_HEADERS)
        try:
            with _opener.open(request, timeout=30) as response:
                _page_cache[path] = (response.status, response.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as error:
            _page_cache[path] = (error.code, error.read().decode("utf-8", "replace"))
    return _page_cache[path]


def video_file_info(src):
    """Return (status, content_type, total_bytes) for a video URL, downloading one byte.

    Shopify's video CDN answers HEAD requests with 404, so this asks for byte 0 only.
    """
    url = "https:" + src if src.startswith("//") else src
    headers = dict(_HEADERS, Range="bytes=0-0")
    try:
        with _opener.open(urllib.request.Request(url, headers=headers), timeout=30) as response:
            content_range = response.headers.get("Content-Range", "")
            total = int(content_range.rsplit("/", 1)[1]) if "/" in content_range else None
            return response.status, response.headers.get("Content-Type", ""), total
    except urllib.error.HTTPError as error:
        return error.code, "", None


_VIDEO_RE = re.compile(r'<video\b[^>]*\bclass="[^"]*\bhero__video\b[^"]*"[^>]*>(.*?)</video>', re.S)
_SOURCE_RE = re.compile(r"<source\b([^>]*)>")
_ATTR_RE = re.compile(r'([a-zA-Z-]+)="([^"]*)"')


def hero_videos(html):
    """Return the hero videos on a page, each as a list of its <source> attribute dicts."""
    return [
        [dict(_ATTR_RE.findall(attrs)) for attrs in _SOURCE_RE.findall(body)]
        for body in _VIDEO_RE.findall(html)
    ]


class _TextExtractor(HTMLParser):
    """Collects what a visitor can read: text, alt/title/aria-label, and meta descriptions."""

    SKIP = {"script", "style", "noscript", "svg"}
    META = {"description", "og:title", "og:description", "twitter:title", "twitter:description"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in self.SKIP:
            self._skip_depth += 1
            return
        for name in ("alt", "title", "aria-label", "placeholder"):
            if attrs.get(name):
                self.parts.append(attrs[name])
        if tag == "meta" and (attrs.get("name") in self.META or attrs.get("property") in self.META):
            self.parts.append(attrs.get("content") or "")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if not self._skip_depth:
            self.parts.append(data)


def visible_text(html):
    """Readable text of a page, without markup, scripts or URLs, whitespace collapsed."""
    extractor = _TextExtractor()
    extractor.feed(html)
    return re.sub(r"\s+", " ", " ".join(extractor.parts))
