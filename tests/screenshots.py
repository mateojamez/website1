"""Responsive screenshot check. Usage: python tests/screenshots.py http://localhost:8000"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGES = {"home": "/"}
for slug in ["receiptshield", "homelab", "wedding-rsvp", "connexpay", "musicmatcher", "mts-automation"]:
    PAGES[slug] = f"/projects/{slug}/"
PAGES["demo-rsvp"] = "/projects/wedding-rsvp/demo/rsvp.html"
PAGES["demo-dashboard"] = "/projects/wedding-rsvp/demo/dashboard/"
WIDTHS = [375, 768, 1280]
OUT = Path(__file__).parent / "screenshots"


def main(base):
    base = base.rstrip("/")
    OUT.mkdir(exist_ok=True)
    failures = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path in PAGES.items():
            for w in WIDTHS:
                page = browser.new_page(viewport={"width": w, "height": 900}, reduced_motion="reduce")
                try:
                    resp = page.goto(base + path, wait_until="networkidle")
                    status = resp.status if resp else None
                    if status != 200:
                        failures.append(f"{name}-{w} status {status}")
                        print(f"FAIL {name}-{w}: status {status}")
                    sw, iw = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
                    ok = sw <= iw
                    print(f"{'ok  ' if ok else 'FAIL'} {name}-{w}: status={status} scrollWidth={sw} innerWidth={iw}")
                    if not ok:
                        failures.append(f"{name}-{w}")
                    if name != "home" and not name.startswith("demo-"):
                        sv, dv = page.evaluate(
                            "(() => {const s=document.querySelector('.diagram svg'); return [s.getBoundingClientRect().width, s.parentElement.getBoundingClientRect().width];})()")
                        okd = sv <= dv + 0.5
                        print(f"{'ok  ' if okd else 'FAIL'} {name}-{w} diagram: svg={sv:.1f} parent={dv:.1f}")
                        if not okd:
                            failures.append(f"{name}-{w} diagram wider than parent")
                        if w == 375:
                            hs = page.evaluate(
                                "[...document.querySelectorAll('svg text')].map(t => t.getBoundingClientRect().height)")
                            small = [round(h, 1) for h in hs if h < 11]
                            okt = bool(hs) and not small
                            print(f"{'ok  ' if okt else 'FAIL'} {name}-375 text: {len(hs)} labels, min height {min(hs):.1f}px")
                            if not okt:
                                failures.append(f"{name}-375 small text {small}")
                    page.screenshot(path=str(OUT / f"{name}-{w}.png"), full_page=True)
                    if name == "home" and w == 1280:
                        n = page.evaluate("document.querySelectorAll('a[href]').length")
                        page.evaluate("document.activeElement && document.activeElement.blur()")
                        seen = 0
                        for _ in range(n):
                            page.keyboard.press("Tab")
                            info = page.evaluate(
                                "(() => {const e=document.activeElement; const c=getComputedStyle(e); return [e.tagName, e.getAttribute('href'), c.outlineStyle, c.outlineWidth];})()")
                            if info[0] == "A":
                                seen += 1
                                if info[2] == "none" or info[3] == "0px":
                                    failures.append(f"focus {info[1]}")
                                    print(f"FAIL focus outline {info[2]} {info[3]} on {info[1]}")
                        print(f"{'ok  ' if seen == n else 'FAIL'} home-1280 tab: {seen}/{n} links reached with outline")
                        if seen != n:
                            failures.append("tab coverage")
                finally:
                    page.close()
        browser.close()
    if failures:
        print("FAILED:", failures)
        sys.exit(1)
    print("all assertions passed")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000")
