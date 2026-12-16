"""Browser checks for the nav, the project pager, and the footer. Usage: python tests/nav_e2e.py http://localhost:8000"""
import sys
from playwright.sync_api import sync_playwright

SLUGS = ["receiptshield", "homelab", "wedding-rsvp", "connexpay", "musicmatcher", "mts-automation"]


def main(base):
    base = base.rstrip("/")
    errors, failed = [], []

    def case(name, fn):
        try:
            fn()
            print(f"ok   {name}")
        except Exception as e:  # noqa: BLE001
            failed.append(name)
            print(f"FAIL {name}: {e}")

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def new_page(motion="no-preference"):
            page = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion=motion).new_page()
            page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            return page

        def c1():
            # Home from lower on the home page scrolls to the top without reloading.
            page = new_page()
            page.goto(base + "/", wait_until="load")
            page.evaluate("window.__stay = 1")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.click("nav.nav a:has-text('Home')")
            page.wait_for_function("window.scrollY === 0", timeout=3000)
            assert page.evaluate("window.__stay") == 1, "page reloaded"
            assert page.url.endswith("/#home"), page.url
            page.close()

        def c2():
            # With motion allowed the scroll animates: partway through, it has not arrived yet.
            page = new_page()
            page.goto(base + "/", wait_until="load")
            page.click("nav.nav a:has-text('Projects')")
            page.wait_for_timeout(60)
            mid = page.evaluate("window.scrollY")
            target = page.evaluate("Math.min(document.getElementById('projects').getBoundingClientRect().top + window.scrollY - 96, document.documentElement.scrollHeight - innerHeight)")
            assert 0 < mid < target, f"not animating: scrollY {mid}, target {target}"
            page.close()

        def c3():
            # Reduced motion jumps straight there.
            page = new_page("reduce")
            page.goto(base + "/", wait_until="load")
            target = page.evaluate("Math.min(document.getElementById('projects').getBoundingClientRect().top + window.scrollY - 96, document.documentElement.scrollHeight - innerHeight)")
            page.click("nav.nav a:has-text('Projects')")
            page.wait_for_timeout(60)
            y = page.evaluate("window.scrollY")
            assert abs(y - target) < 2, f"scrollY {y} after 60 ms, target {target}"
            page.close()

        def c4():
            # Nav order and the Home link from a case study.
            page = new_page()
            page.goto(base + "/projects/homelab/", wait_until="load")
            names = page.eval_on_selector_all("nav.nav > a", "els => els.map(e => e.textContent.trim())")
            assert names == ["Home", "About", "Projects"], names
            page.click("nav.nav a:has-text('Home')")
            page.wait_for_url("**/#home")
            assert page.evaluate("document.getElementById('home') !== null")
            page.close()

        def c5():
            # Next walks the whole list in order, Previous walks it back.
            page = new_page("reduce")
            page.goto(base + f"/projects/{SLUGS[0]}/", wait_until="load")
            assert page.locator("a[rel=prev]").count() == 0, "first project has a Previous link"
            for slug in SLUGS[1:]:
                page.click("a[rel=next]")
                page.wait_for_url(f"**/projects/{slug}/")
            assert page.locator("a[rel=next]").count() == 0, "last project has a Next link"
            for slug in reversed(SLUGS[:-1]):
                page.click("a[rel=prev]")
                page.wait_for_url(f"**/projects/{slug}/")
            page.close()

        def c6():
            # Footer links, and the pager fits a phone screen.
            page = browser.new_context(viewport={"width": 375, "height": 800}).new_page()
            page.goto(base + "/projects/homelab/", wait_until="load")
            names = page.eval_on_selector_all("footer a", "els => els.map(e => e.textContent.trim())")
            assert names == ["GitHub", "LinkedIn", "Résumé", "Email"], names
            width = page.evaluate("document.documentElement.scrollWidth")
            assert width <= 375, f"page scrolls sideways: {width}"
            page.close()

        case("1 Home scrolls to the top without a reload", c1)
        case("2 nav scroll animates", c2)
        case("3 reduced motion jumps", c3)
        case("4 nav order and Home from a case study", c4)
        case("5 next and previous walk the project list", c5)
        case("6 footer links and phone width", c6)
        browser.close()

    if errors:
        failed.append("console")
        print("FAIL console/page errors: " + "; ".join(errors))
    if failed:
        return 1
    print("all assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"))
