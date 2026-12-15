"""Pixel-compare guard: Circuit must render exactly as it did before the token refactor.
Usage: python tests/circuit_baseline.py capture|compare [base_url]   (default http://localhost:8000)
capture writes tests/screenshots/baseline/*.png; compare re-shoots and fails on any byte difference.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGES = {"home": "/", "homelab": "/projects/homelab/", "wedding-rsvp": "/projects/wedding-rsvp/"}
BASE_DIR = Path(__file__).parent / "screenshots" / "baseline"
NEW_DIR = Path(__file__).parent / "screenshots" / "compare"


def shoot(base, out):
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path in PAGES.items():
            page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
            page.goto(base + path, wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.evaluate("Promise.all([...document.images].map(i => i.decode().catch(() => {})))")
            page.wait_for_timeout(300)
            page.screenshot(path=str(out / f"{name}.png"), full_page=True)
            page.close()
        browser.close()


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    base = (argv[2] if len(argv) > 2 else "http://localhost:8000").rstrip("/")
    if mode == "capture":
        shoot(base, BASE_DIR)
        print(f"captured {len(PAGES)} pages to {BASE_DIR}")
        return 0
    if mode == "compare":
        # Rendering is occasionally off by a few bytes run to run (font/image timing), so a page
        # passes if any of 3 shots is identical; a real change differs on every shot.
        bad, pending = 0, list(PAGES)
        for _ in range(3):
            shoot(base, NEW_DIR)
            pending = [n for n in pending
                       if not (BASE_DIR / f"{n}.png").is_file()
                       or (BASE_DIR / f"{n}.png").read_bytes() != (NEW_DIR / f"{n}.png").read_bytes()]
            if not pending:
                break
        for name in PAGES:
            if name in pending:
                print(f"FAIL {name}: pixels differ")
                bad += 1
            else:
                print(f"ok   {name}: identical")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
