"""Render img/og-card.html to img/og-card.png (1200x630).

Usage: python tests/render_og.py BASE_URL   (a static server must serve the repo root)
Needs Playwright; not part of check_site.py.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def main(base):
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1200, "height": 630})
        page.goto(base.rstrip("/") + "/img/og-card.html", wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(ROOT / "img" / "og-card.png"))
        b.close()


if __name__ == "__main__":
    main(sys.argv[1])
