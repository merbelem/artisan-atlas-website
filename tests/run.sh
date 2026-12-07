#!/bin/sh
# Run the storefront checks in this folder.
#
#   tests/run.sh                 check the live site
#   tests/run.sh --theme <id>    check an unpublished or dev theme (shopify theme list)
#   tests/run.sh --local         check `shopify theme dev` on 127.0.0.1:9292
#
# Any further arguments go to unittest, e.g. `tests/run.sh --theme 123 -k hero`.
set -e
cd "$(dirname "$0")"

SITE_URL="https://theartisanatlas.com"
PREVIEW_THEME_ID=""

case "$1" in
  --theme)
    [ -n "$2" ] || { echo "usage: tests/run.sh --theme <theme id>" >&2; exit 2; }
    SITE_URL="https://vhvbmh-wb.myshopify.com"
    PREVIEW_THEME_ID="$2"
    shift 2
    ;;
  --local)
    SITE_URL="http://127.0.0.1:9292"
    shift
    ;;
esac

echo "Checking ${SITE_URL}${PREVIEW_THEME_ID:+ (theme $PREVIEW_THEME_ID)}"
export SITE_URL PREVIEW_THEME_ID
exec python3 -m unittest discover -s . -p 'test_*.py' "$@"
