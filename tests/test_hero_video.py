"""Hero videos send phones Shopify's 720p file and everything else the 1080p file.

See snippets/hero-video.liquid. The 720p URL is built from the 1080p one, because
Liquid doesn't list it. If Shopify renames its video files, these checks fail
instead of the phone saving silently disappearing.
"""
import unittest

from storefront import HERO_VIDEO_PAGES, get_page, hero_videos, video_file_info

PHONE_MEDIA = "(max-width: 749px)"


def _hero_sources():
    """Yield (page, phone_source, default_source) for every hero video with two sources."""
    for path in HERO_VIDEO_PAGES:
        _, html = get_page(path)
        for sources in hero_videos(html):
            if len(sources) == 2:
                yield path, sources[0], sources[1]


class HeroVideoTests(unittest.TestCase):
    def test_phones_get_720p_then_others_get_1080p(self):
        for path in HERO_VIDEO_PAGES:
            with self.subTest(page=path):
                status, html = get_page(path)
                self.assertEqual(status, 200)
                videos = hero_videos(html)
                self.assertTrue(videos, f"{path}: no hero video found")
                for sources in videos:
                    self.assertEqual(
                        len(sources), 2,
                        f"{path}: expected a 720p and a 1080p <source>, found {len(sources)}",
                    )
                    phone, default = sources
                    self.assertEqual(phone.get("media"), PHONE_MEDIA, f"{path}: first source isn't limited to phones")
                    self.assertIn("HD-720p", phone.get("src", ""), f"{path}: phone source isn't the 720p file")
                    self.assertNotIn("media", default, f"{path}: fallback source must not have a media query")
                    self.assertIn("HD-1080p", default.get("src", ""), f"{path}: fallback source isn't the 1080p file")

    def test_both_files_exist_and_720p_is_smaller(self):
        checked = 0
        for path, phone, default in _hero_sources():
            with self.subTest(page=path):
                phone_status, phone_type, phone_size = video_file_info(phone["src"])
                default_status, default_type, default_size = video_file_info(default["src"])
                self.assertIn(phone_status, (200, 206), f"{path}: 720p file returned {phone_status}")
                self.assertIn(default_status, (200, 206), f"{path}: 1080p file returned {default_status}")
                self.assertTrue(phone_type.startswith("video/"), f"{path}: 720p file is {phone_type!r}, not a video")
                self.assertTrue(default_type.startswith("video/"), f"{path}: 1080p file is {default_type!r}, not a video")
                self.assertLess(phone_size, default_size, f"{path}: 720p file isn't smaller than 1080p")
            checked += 1
        self.assertGreater(checked, 0, "no hero video with both sources to check")


if __name__ == "__main__":
    unittest.main()
