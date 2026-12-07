# Storefront checks

Small checks that load real storefront pages and test what visitors get. They use
only Python's standard library, so there is nothing to install.

```sh
tests/run.sh                    # the live site
tests/run.sh --theme <id>       # an unpublished or dev theme (find ids with `shopify theme list`)
tests/run.sh --local            # `shopify theme dev` on 127.0.0.1:9292
tests/run.sh --theme <id> -k hero   # only checks whose name contains "hero"
```

Run them after a change, against the dev theme before merging and against the
live site after. The page checks aren't run on GitHub, because they need a running
preview and Shopify rate-limits repeated requests. Each page is fetched once per run.
`test_copy_source.py` needs no preview, so it also runs on every pull request.

## What's checked

| File | Checks |
|---|---|
| `test_pages.py` | Key pages return 200 and show no Liquid errors. |
| `test_hero_video.py` | Hero videos offer phones the 720p file first, then 1080p; both files exist and 720p is smaller. |
| `test_copy.py` | Rendered pages: no claims or names we've agreed not to publish (Paris, open-air firing, partner and village names, …). Also covers copy written in Shopify admin. |
| `test_copy_source.py` | The same rules on the theme files (template and settings JSON, English locale, Liquid text). No preview needed; runs on every PR. |

Both copy checks read their rules from `copy_rules.py`.

On every pull request, GitHub runs:
- **Copy rules:** `test_copy_source.py` (`.github/workflows/copy-rules.yml`).
- **Theme Check**, Shopify's linter (`.github/workflows/theme-check.yml`, rules in `.theme-check.yml`). Run it locally with `shopify theme check`.

## Adding a check

- New page: add its path to `KEY_PAGES` (and `HERO_VIDEO_PAGES` if its hero has a video) in `storefront.py`.
- New copy rule: add a pattern and the reason to `BANNED` in `copy_rules.py`. Remove it when the rule no longer applies.
- New behaviour: add a `test_<topic>.py` with a `unittest.TestCase`, using `get_page()` from `storefront.py`.

When a bug is fixed, add a check that would have caught it.

Shopify's GitHub sync ignores this folder, because it isn't a theme folder.
