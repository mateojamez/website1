"""End-to-end check of the wedding RSVP demo window. Usage: python tests/demo_e2e.py http://localhost:8000"""
import sys
from playwright.sync_api import sync_playwright, expect

KEY = "wedding-rsvp-demo-v1"
SEED_COMING = "1 of 2"  # Lena and Omar Haddad, reception, from demo-seed.js


def row_for(frame, name):
    return frame.locator("#dashboard-body tr", has=frame.locator("td", has_text=name))


def main(base):
    base = base.rstrip("/")
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.goto(base + "/projects/wedding-rsvp/", wait_until="networkidle")
        page.evaluate(f"localStorage.removeItem('{KEY}')")
        page.reload(wait_until="networkidle")
        frame = page.frame_locator("iframe.window-frame")

        # 1. One typo in a long surname still finds the invitation.
        frame.locator("#guest-name").fill("Castelanos")
        frame.locator("#form-find").evaluate("f => f.requestSubmit()")
        expect(frame.locator("#form-rsvp")).to_be_visible()
        expect(frame.locator("#party-title")).to_contain_text("Castellanos")
        print("ok   1 typo search opens the household form")

        # 2. A shared last name shows a choose list.
        frame.locator("#btn-reset-party").click()
        frame.locator("#guest-name").fill("Haddad")
        frame.locator("#form-find").evaluate("f => f.requestSubmit()")
        expect(frame.locator(".rsvp-choice").first).to_be_visible()
        n = frame.locator(".rsvp-choice").count()
        assert n >= 2, f"choose list has {n} entries"
        print(f"ok   2 choose list shows {n} entries")

        # 3. Answer every event, add an HTML-looking note, send.
        frame.locator(".rsvp-choice", has_text="Lena and Omar Haddad").click()
        expect(frame.locator("#form-rsvp")).to_be_visible()
        for fs in frame.locator(".rsvp-event-field").all():
            slug = fs.get_attribute("data-event-slug")
            fs.locator(f'input[name="attending-{slug}"][value="yes"]').check()
            count = fs.locator(f'input[name="count-{slug}"]')
            if count.count():
                count.fill("2")
        frame.locator('input[name="note"]').fill("<b>x</b>")
        frame.locator('#form-rsvp button[type="submit"]').click()
        expect(frame.locator("#rsvp-message")).to_contain_text("Your RSVP is saved")
        print("ok   3 RSVP saved")

        # 4. The dashboard shows the new answers and the literal note.
        page.get_by_role("tab", name="Couple's view").click()
        row = row_for(frame, "Lena and Omar Haddad")
        expect(row).to_be_visible()
        expect(row).to_contain_text("2 of 2")
        note_cell = row.locator("td").nth(-2)
        text = note_cell.text_content()
        assert "<b>x</b>" in text, f"note text was {text!r}"
        assert note_cell.locator("b").count() == 0, "note was parsed as HTML"
        print("ok   4 dashboard shows new answers and literal <b>x</b>")

        # 5. Open full screen follows the tab.
        href = page.locator("[data-window-open]").get_attribute("href")
        assert href.endswith("/demo/dashboard/"), href
        print(f"ok   5 open-full-screen href {href}")

        # 6. Reset restores the seed answers.
        page.locator("[data-window-reset]").click()
        row = row_for(frame, "Lena and Omar Haddad")
        expect(row).to_contain_text(SEED_COMING)
        expect(row.locator("td").nth(-2)).to_have_text("—")
        print("ok   6 reset restores seed answers")

        # 7. Arrow keys move focus between tabs.
        page.get_by_role("tab", name="Couple's view").focus()
        page.keyboard.press("ArrowLeft")
        expect(page.locator("#demo-tab-guest")).to_be_focused()
        page.keyboard.press("ArrowRight")
        expect(page.locator("#demo-tab-couple")).to_be_focused()
        print("ok   7 arrow keys move focus between tabs")
        browser.close()
    if errors:
        print("FAILED console errors:")
        for e in errors:
            print("  ", e)
        sys.exit(1)
    print("all assertions passed")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000")
