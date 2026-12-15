"""Browser checks for the theme picker. Usage: python tests/themes_e2e.py http://localhost:8000"""
import sys
import time
from playwright.sync_api import sync_playwright

THEMES = [("tech", "Circuit", "Lexend"), ("midnight", "Midnight", "Space Grotesk"),
          ("snowfall", "Snowfall", "Fredoka"), ("webslinger", "Webslinger", "Bangers"),
          ("victory-lap", "Victory Lap", "Racing Sans One"), ("tide-pool", "Tide Pool", "Pacifico")]
MAIN = "getComputedStyle(document.documentElement).getPropertyValue('--main').trim()"
THEME = "document.documentElement.getAttribute('data-theme')"
ACTIVE = "(() => { const e = document.activeElement; return e.className + '|' + (e.dataset.id || ''); })()"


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

        def ctx(w=1280, h=900, **kw):
            return browser.new_context(viewport={"width": w, "height": h}, **kw)

        def open_page(c, path="/", wait=True):
            page = c.new_page()
            page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            page.goto(base + path, wait_until="load")
            return page

        def open_menu(page):
            page.click(".theme-dot")
            page.wait_for_selector(".theme-menu:not([hidden])")

        circuit_main = {}

        def c1():
            c = ctx()
            page = open_page(c)
            assert page.evaluate(THEME) == "tech", page.evaluate(THEME)
            circuit_main["v"] = page.evaluate(MAIN)
            c.close()
            c = ctx(color_scheme="dark")
            page = open_page(c)
            assert page.evaluate(THEME) == "midnight", page.evaluate(THEME)
            assert page.locator("#theme-css").count() == 1, "#theme-css missing"
            assert page.evaluate(MAIN) != circuit_main["v"], "dark --main still Circuit's"
            c.close()

        def c2():
            c = ctx()
            page = open_page(c)
            assert page.locator("nav.nav > .theme-dot").count() == 1, "dot missing from nav"
            open_menu(page)
            assert page.get_attribute(".theme-dot", "aria-expanded") == "true"
            rows = page.locator(".theme-opt")
            assert rows.count() == 6, rows.count()
            page.evaluate("document.fonts.ready")
            for i, (_, name, font) in enumerate(THEMES):
                got = rows.nth(i).locator("span").text_content()
                assert got == name, f"row {i}: {got!r} != {name!r}"
                fam = rows.nth(i).locator("span").evaluate("e => getComputedStyle(e).fontFamily")
                assert font in fam, f"{name}: font-family {fam}"
            assert page.locator(".theme-menu").get_attribute("role") == "menu"
            assert page.locator(".theme-menu-title").text_content() == "Themes"
            c.close()

        def c3():
            c = ctx()
            page = open_page(c)
            for i, (tid, name, _) in enumerate(THEMES):
                if tid == "tech":
                    continue
                open_menu(page)
                page.locator(".theme-opt").nth(i).click()
                assert page.evaluate(THEME) == tid, page.evaluate(THEME)
                page.wait_for_function(f"{MAIN} !== {circuit_main['v']!r}", timeout=5000)
                assert page.evaluate("localStorage.theme") == tid
                assert page.locator("#theme-css").get_attribute("href") == f"/themes/{tid}.css"
                assert page.locator(".theme-menu").is_hidden(), "menu stayed open"
                assert page.evaluate("document.activeElement.className") == "theme-dot"
            open_menu(page)
            page.locator(".theme-opt").nth(0).click()
            assert page.evaluate(THEME) == "tech"
            assert page.locator("#theme-css").count() == 0, "#theme-css not removed"
            assert page.evaluate(MAIN) == circuit_main["v"]
            assert page.evaluate("localStorage.theme") == "tech"
            c.close()

        def c4():
            c = ctx()
            page = open_page(c)
            open_menu(page)
            page.locator(".theme-opt").nth(5).click()
            page.reload(wait_until="load")
            assert page.evaluate(THEME) == "tide-pool", page.evaluate(THEME)
            page.goto(base + "/projects/homelab/", wait_until="load")
            assert page.evaluate(THEME) == "tide-pool", page.evaluate(THEME)
            c.close()
            c = ctx(color_scheme="dark")
            page = open_page(c)
            assert page.evaluate(THEME) == "midnight"
            open_menu(page)
            page.locator(".theme-opt").nth(0).click()
            page.reload(wait_until="load")
            assert page.evaluate(THEME) == "tech", "dark + saved Circuit should stay tech"
            c.close()

        def c5():
            c = ctx()
            page = open_page(c)
            page.focus(".theme-dot")
            page.keyboard.press("Enter")
            page.wait_for_selector(".theme-menu:not([hidden])")
            assert page.evaluate(ACTIVE) == "theme-opt|tech", page.evaluate(ACTIVE)
            page.keyboard.press("ArrowDown")
            assert page.evaluate(ACTIVE) == "theme-opt|midnight", page.evaluate(ACTIVE)
            page.keyboard.press("ArrowUp")
            page.keyboard.press("ArrowUp")
            assert page.evaluate(ACTIVE) == "theme-opt|tide-pool", "ArrowUp should wrap to last"
            page.keyboard.press("ArrowDown")
            assert page.evaluate(ACTIVE) == "theme-opt|tech", "ArrowDown should wrap to first"
            page.keyboard.press("ArrowDown")
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")
            assert page.evaluate(THEME) == "snowfall", page.evaluate(THEME)
            assert page.locator(".theme-menu").is_hidden()
            assert page.evaluate("document.activeElement.className") == "theme-dot"
            page.keyboard.press("Space")
            page.wait_for_selector(".theme-menu:not([hidden])")
            assert page.evaluate(ACTIVE) == "theme-opt|snowfall", "focus should land on the checked row"
            page.keyboard.press("Escape")
            assert page.locator(".theme-menu").is_hidden(), "Escape did not close"
            assert page.evaluate("document.activeElement.className") == "theme-dot"
            open_menu(page)
            page.mouse.click(10, 600)
            assert page.locator(".theme-menu").is_hidden(), "outside click did not close"
            c.close()

        def c6():
            c = ctx()
            c.add_init_script("Storage.prototype.getItem = function () { throw new Error('blocked'); };"
                              "Storage.prototype.setItem = function () { throw new Error('blocked'); };")
            page = open_page(c)
            assert page.evaluate(THEME) == "tech"
            open_menu(page)
            page.locator(".theme-opt").nth(2).click()
            assert page.evaluate(THEME) == "snowfall", "pick should still apply"
            c.close()

        def c7():
            c = ctx(java_script_enabled=False)
            page = c.new_page()
            page.goto(base + "/", wait_until="load")
            html = page.locator("html")
            assert html.get_attribute("data-theme") == "tech"
            main = html.evaluate("e => getComputedStyle(e).getPropertyValue('--main').trim()")
            assert main == circuit_main["v"], f"--main {main!r} != Circuit's {circuit_main['v']!r}"
            c.close()

        def c8():
            c = ctx(375, 800)
            page = open_page(c)
            open_menu(page)
            page.wait_for_timeout(400)
            sw, iw = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
            assert sw <= iw, f"scrollWidth {sw} > innerWidth {iw}"
            b = page.locator(".theme-menu").bounding_box()
            assert b["x"] >= 0 and b["y"] >= 0 and b["x"] + b["width"] <= iw and b["y"] + b["height"] <= 800, b
            c.close()

        def c9():
            c = ctx(reduced_motion="reduce")
            page = open_page(c)
            open_menu(page)
            running = page.evaluate("document.getAnimations().filter(a => a.playState === 'running').length")
            assert running == 0, f"{running} animations running"
            c.close()

        def c10():
            for path in ("/", "/projects/homelab/"):
                c = ctx()
                c.add_init_script("try { localStorage.setItem('theme', 'midnight'); } catch (e) {}")

                def slow(route):
                    time.sleep(1.5)
                    route.continue_()

                c.route("**/themes/midnight.css", slow)
                page = c.new_page()
                page.goto(base + path, wait_until="load")
                page.wait_for_timeout(300)
                fcp = page.evaluate("(performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime")
                end = page.evaluate("(performance.getEntriesByType('resource').filter(r => r.name.endsWith('/themes/midnight.css'))[0] || {}).responseEnd")
                assert fcp and end, f"{path}: fcp={fcp} responseEnd={end}"
                assert fcp >= end, f"{path}: first paint at {fcp:.0f} ms before theme CSS arrived at {end:.0f} ms"
                c.close()

        for name, fn in [("1 default and dark default", c1), ("2 mouse opens menu, names and fonts", c2),
                         ("3 pick each theme", c3), ("4 persistence", c4), ("5 keyboard", c5),
                         ("6 broken storage", c6), ("7 javascript off", c7), ("8 phone", c8),
                         ("9 reduced motion", c9), ("10 saved theme applies before first paint", c10)]:
            case(name, fn)
        browser.close()
    if errors:
        print("ERRORS:", errors)
        failed.append("console/page errors")
    if failed:
        print("FAILED:", failed)
        sys.exit(1)
    print("all assertions passed")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000")
