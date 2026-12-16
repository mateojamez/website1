"""Browser checks for the home page motion. Usage: python tests/motion_e2e.py http://localhost:8000"""
import sys
from playwright.sync_api import sync_playwright

REVEAL_OPACITY = "Array.from(document.querySelectorAll('[data-reveal]')).map(e => getComputedStyle(e).opacity)"
INFINITE = """() => document.getAnimations()
  .filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity)
  .map(a => a.effect.target.tagName.toLowerCase() + '.' + (a.effect.target.getAttribute('class') || '').replace(/ /g, '.'))"""
FINITE_RUNNING = """() => document.getAnimations()
  .filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations !== Infinity).length"""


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

        def watch(page):
            page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            return page

        def fresh(w=1280, h=900, **kw):
            page = watch(browser.new_page(viewport={"width": w, "height": h}, **kw))
            page.goto(base + "/", wait_until="load")
            return page

        def c1():
            page = fresh(reduced_motion="reduce")
            running = page.evaluate("document.getAnimations().filter(a => a.playState === 'running').length")
            assert running == 0, f"{running} animations running"
            ops = page.evaluate(REVEAL_OPACITY)
            assert ops and all(o == "1" for o in ops), f"opacities {ops}"
            assert not page.evaluate("document.documentElement.classList.contains('motion-ready')"), "motion-ready set"
            page.close()

        def c2():
            ctx = browser.new_context(java_script_enabled=False, viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            page.goto(base + "/", wait_until="load")
            ops = [page.locator("[data-reveal]").nth(i).evaluate("e => getComputedStyle(e).opacity")
                   for i in range(page.locator("[data-reveal]").count())]
            assert ops and all(o == "1" for o in ops), f"opacities {ops}"
            ctx.close()

        def c3():
            page = fresh()
            page.wait_for_timeout(1500)
            n = page.evaluate(FINITE_RUNNING)
            assert n == 0, f"{n} finite animations still running"
            inf = page.evaluate(INFINITE)
            assert len(inf) == 11, f"infinite animations: {inf}"
            has = lambda cls: sum(1 for t in inf if cls in t.split(".")[1:])
            assert has("feature") == 1 and has("status-dot") == 1, f"targets {inf}"
            assert sum(1 for t in inf if t.startswith("path.") and "pulse" in t.split(".")) == 2, f"pulses {inf}"
            assert has("chip") == 7, f"chips {inf}"
            page.close()

        def c4():
            page = fresh()
            page.wait_for_timeout(1200)
            for sel in (".feature",):
                page.hover(sel)
                page.wait_for_timeout(300)
                t = page.eval_on_selector(sel, "e => getComputedStyle(e).transform")
                assert t != "none", f"{sel} transform is none on hover"
            page.hover(".hero .photo")
            page.wait_for_timeout(300)
            t = page.eval_on_selector(".hero .photo", "e => getComputedStyle(e).transform")
            assert t == "none", f"photo moves on hover: {t}"
            page.close()

        def c5():
            page = fresh(h=800)
            before = page.evaluate("Array.from(document.querySelectorAll('a.card')).filter(c => !c.classList.contains('in-view')).length")
            assert before >= 1, "every card already in view at load (800 px viewport)"
            page.locator("a.card").last.scroll_into_view_if_needed()
            # Wait for the fade to finish, not a fixed time: a fixed 600 ms caught the last card at 0.999 opacity.
            try:
                page.wait_for_function("Array.from(document.querySelectorAll('a.card')).every(c => c.classList.contains('in-view') && getComputedStyle(c).opacity === '1')", timeout=2000)
            except Exception:  # noqa: BLE001 - the assertion below reports which card
                pass
            bad = page.evaluate("Array.from(document.querySelectorAll('a.card')).filter(c => !c.classList.contains('in-view') || getComputedStyle(c).opacity !== '1').map(c => c.getAttribute('href') + ' in-view=' + c.classList.contains('in-view') + ' opacity=' + getComputedStyle(c).opacity)")
            assert not bad, f"{len(bad)} cards not revealed: {bad}"
            page.close()

        def c6():
            page = fresh(h=800)
            assert not page.evaluate("Array.from(document.querySelectorAll('a.card')).pop().classList.contains('in-view')"), \
                "last card already in view before focus (800 px viewport)"
            page.evaluate("Array.from(document.querySelectorAll('a.card')).pop().focus()")
            page.wait_for_timeout(600)
            assert page.evaluate("Array.from(document.querySelectorAll('a.card')).pop().classList.contains('in-view')"), "no in-view"
            page.close()

        def c7():
            page = watch(browser.new_page(viewport={"width": 375, "height": 800}))
            page.goto(base + "/", wait_until="commit")
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(100)
            sw, iw = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
            assert sw <= iw, f"scrollWidth {sw} > innerWidth {iw}"
            page.close()

        def c8():
            page = fresh()
            page.wait_for_timeout(800)
            page.emulate_media(media="print")
            ops = page.evaluate(REVEAL_OPACITY)
            assert ops and all(o == "1" for o in ops), f"print opacities {ops}"
            page.close()

        def c9():
            for width in (720, 1280):
                page = fresh(width, 900)
                page.locator("#about").scroll_into_view_if_needed()
                page.wait_for_timeout(800)
                chips = page.locator(".chip")
                assert chips.count() == 7, f"{chips.count()} chips at {width}"
                for i in range(chips.count()):
                    chip = chips.nth(i)
                    label = chip.get_attribute("data-label")
                    chip.hover()
                    page.wait_for_timeout(300)
                    op = chip.evaluate("e => getComputedStyle(e, '::after').opacity")
                    assert op == "1", f"{width}px '{label}': pill opacity {op}"
                    box = chip.evaluate("""e => {
                      const r = e.getBoundingClientRect(), s = getComputedStyle(e, '::after');
                      const w = parseFloat(s.width);
                      const tx = s.transform === 'none' ? 0 : new DOMMatrix(s.transform).m41;
                      const left = r.left + parseFloat(getComputedStyle(e).borderLeftWidth) + parseFloat(s.left) + tx;
                      return [left, left + w, window.innerWidth];
                    }""")
                    assert 0 <= box[0] and box[1] <= box[2], f"{width}px '{label}': pill spans {box[0]}..{box[1]} of {box[2]}"
                    sw, iw = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
                    assert sw <= iw, f"{width}px '{label}': scrollWidth {sw} > innerWidth {iw}"
                page.close()

        case("1 reduced motion is still and visible", c1)
        case("2 JavaScript off keeps content visible", c2)
        case("3 load animations finish, eleven loops remain", c3)
        case("4 hover transforms work after load", c4)
        case("5 cards reveal on scroll", c5)
        case("6 keyboard focus reveals a card", c6)
        case("7 no horizontal overflow mid-animation at 375", c7)
        case("8 print shows unrevealed sections", c8)
        case("9 side tile label pill stays inside the viewport", c9)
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
