# Project Windows Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a theme-styled window to the wedding case study that runs the source repo's real RSVP flow on fictional data, and rewrite that case study to match the source's current code.

**Architecture:** The source repo's RSVP and dashboard pages are copied into `projects/wedding-rsvp/demo/` with one swap: the four database calls go to `demo-db.js`, an in-browser fake that ports the SQL rules and stores fictional data in `localStorage`. The case study embeds the demo in an `iframe` inside a window component styled from theme tokens, with a little vanilla JS for tabs, **Open full screen**, and **Reset demo**.

**Tech Stack:** Plain HTML, CSS, vanilla ES modules. Node 22 `node --test` for logic tests. Python stdlib `tests/check_site.py`. Playwright (Python, in `~/workspaces/career/.venv`) for the end-to-end and screenshot checks.

**Spec:** `docs/superpowers/specs/2026-11-25-project-windows-design.md` (approved November 30, 2026). The November 3 spec's anti-goals also apply.

## Global Constraints

- Branch `project-windows`. Do not push or merge without Matthew's go-ahead; merging `main` publishes `mateojamez.com`.
- Source snapshot: the source repo at commit `cae2b15`. Its local path is in `docs/superpowers/sources.local.md` (gitignored). Never write the source repo's name in a committed file or on the site; say "the source repo".
- Never write the source's dashboard folder name anywhere; it's on the banned list. The demo dashboard is `demo/dashboard/`, its module `js/dashboard.js`, and every `id` and class from the source's dashboard name becomes `dashboard`.
- No real couple, guest, initials, address, venue, date, or contact name in the demo. The source hard-codes them in page `<title>`s, footers, crest `<tspan>`s, `css/styles.css` line 2, and three `rsvp-app.js` messages that name a contact.
- No `supabase.co`, project ref, real key, `esm.sh`, or `supabase-js` import in `website1`. The word "supabase" alone is allowed (file `supabase-config.js` stays).
- Demo strings must not trip `BANNED_PATTERNS` in `tests/check_site.py`: no `.local`, `.internal`, or `.lan` hostnames, no dotted quads, no `ddd-ddd-dddd` numbers.
- Every demo page shows the visible text "Demo with fictional guests" and has `<meta name="robots" content="noindex">`.
- Fictional couple for config and crest: Rowan Ellis & Sage Whitaker, crest initials "R&S". Dates in 2027, generic invented venues, no street addresses.
- `localStorage` key: `wedding-rsvp-demo-v1`. Event slugs and order: `ring-ceremony`, `reception`, `open-house`.
- Case study claims come only from the source repo or `~/workspaces/career/master.md`.

## Review Focus

1. **Storage unavailable or throwing** (private browsing, blocked storage): the demo still works for that visit, from memory. Test in Task 2.
2. **Stale or corrupt stored data** (bad JSON, other `version`): the demo reseeds instead of breaking. Test in Task 2.
3. **Markup typed by a visitor** (a note or search like `<b>x</b>`): shown as literal text in the form and the dashboard. Test in Task 5.
4. **Two views open at once** (window plus a full-screen tab): an RSVP saved in one shows in the other after a refresh, because `demo-db.js` reads storage on every call. Test in Task 2.
5. **Phone width** (375 px): no horizontal scroll on the case study, and the window's tabs and buttons fit. Test in Task 5.

---

### Task 1: Demo checks in `check_site.py`

**Files:**
- Modify: `tests/check_site.py`
- Modify (local, gitignored): `tests/banned.local.txt`

**Interfaces:**
- Produces: `check_demo()` in `CHECKS`; `demo_files()` returning every `.html`, `.js`, `.css`, `.svg` under `projects/*/demo/`.

- [ ] **Step 1: Add the source's private terms to `tests/banned.local.txt`.** From the source snapshot's `js/wedding-config.js` and pages: both partners' first and last names, the two street addresses, the temple name, and the Supabase project ref from its `js/supabase-config.js`. Also add `esm.sh` and `supabase.co`. Confirm `git check-ignore tests/banned.local.txt` prints the path.
- [ ] **Step 2: Write `check_demo()`.** Fails when: `projects/wedding-rsvp/demo/rsvp.html` or `projects/wedding-rsvp/demo/dashboard/index.html` is missing; a demo HTML page lacks `<meta name="robots" content="noindex">` or the text "Demo with fictional guests"; any `demo_files()` file fails `scan_banned`. Also add `demo_files()` to the file list in `check_banned()`.
- [ ] **Step 3: Run** `python tests/check_site.py`. Expected: `FAIL demo: missing projects/wedding-rsvp/demo/rsvp.html` (and the dashboard). Every other check still PASSes.
- [ ] **Step 4: Commit** `tests/check_site.py` → `test: add demo checks to site checks`.

### Task 2: Fake database `demo-db.js`

**Files:**
- Create: `projects/wedding-rsvp/demo/js/demo-db.js`, `projects/wedding-rsvp/demo/js/demo-seed.js`
- Test: `tests/demo-db.test.mjs`

**Interfaces:**
- Produces:
  - `STORAGE_KEY = "wedding-rsvp-demo-v1"`
  - `createClient(url?: string, key?: string, opts?: { storage?: Storage, seed?: Db }) -> { rpc(name: string, args: object): Promise<{ data: any, error: { message: string } | null }> }`. Defaults: `storage = globalThis.localStorage`, `seed = SEED`. URL and key are ignored.
  - `resetDemo(storage?: Storage): void` removes `STORAGE_KEY`.
  - `nameWords(value: string): string[]`, `nameWordMatches(typed: string, actual: string): boolean`, `levenshtein(a: string, b: string): number`
  - `SEED: Db` in `demo-seed.js`, where `Db = { version: 1, invitees: {id, name, note}[], invitations: {id, invitee_id, event, seats}[], responses: {invitation_id, coming, updated_at}[] }`.
- Behavior the SQL fixes (port from the source's `supabase/schema.sql` lines 66–183): every `rpc` call reads storage fresh; a write validates everything before changing anything, then saves. Unknown function name → `error.message` `"Unknown function <name>"`. If storage throws, keep the data in memory for the session. If stored JSON doesn't parse or `version !== 1`, reseed.

- [ ] **Step 1: Write the failing tests** in `tests/demo-db.test.mjs`. Use an in-memory `Storage` stand-in and this fixture (not `SEED`):

  | id | name | invitations (event: seats) | answers |
  |---|---|---|---|
  | `a1` | Jordan and Sam Rivers | reception: 2, open-house: 2 | none |
  | `a2` | Casey Rivers | reception: 1 | none |
  | `a3` | The Okafor Family | ring-ceremony: 5, reception: 5, open-house: 5 | reception: 4 |
  | `a5` | Abe Jordana | reception: 1 | none |

  ```js
  test("nameWords drops punctuation and the words and, family, the", () => {
    assert.deepEqual(nameWords("Pat and Lee Doe and Family"), ["pat", "lee", "doe"]);
    assert.deepEqual(nameWords("O'Brien-Smith"), ["o", "brien", "smith"]);
  });
  test("nameWordMatches: exact, 3+ letter prefix, 1 typo at 4-6 letters, 2 at 7+", () => {
    assert.equal(nameWordMatches("matt", "matthew"), true);
    assert.equal(nameWordMatches("ma", "matthew"), false);
    assert.equal(nameWordMatches("jordn", "jordan"), true);
    assert.equal(nameWordMatches("jrdn", "jordan"), false);
    assert.equal(nameWordMatches("wihtaker", "whitaker"), true);
    assert.equal(nameWordMatches("abc", "abd"), false);
  });
  test("find_invitees requires every word and puts exact matches first", async () => {
    assert.deepEqual(names(await rpc("find_invitees", { query: "rivers" })), ["Casey Rivers", "Jordan and Sam Rivers"]);
    assert.deepEqual(names(await rpc("find_invitees", { query: "jordn rivers" })), ["Jordan and Sam Rivers"]);
    assert.deepEqual(names(await rpc("find_invitees", { query: "jordan" })), ["Jordan and Sam Rivers", "Abe Jordana"]);
  });
  test("find_invitees returns nothing for blank, stop-word-only, or 7+ word queries", ...);  // "", "and family", "a b c d e f g" → []
  test("find_invitees returns at most 10", ...);  // fixture of 12 "Pat Lee <n>" → 10 rows
  test("get_invitation returns events in event order with saved answers", async () => {
    const { data } = await rpc("get_invitation", { invitee: "a3" });
    assert.deepEqual(data, { name: "The Okafor Family", note: "", events: [
      { event: "ring-ceremony", seats: 5, coming: null },
      { event: "reception", seats: 5, coming: 4 },
      { event: "open-house", seats: 5, coming: null } ] });
  });
  test("get_invitation of an unknown id returns null data and no error", ...);
  test("submit_rsvp rejects bad input with the SQL's messages and saves nothing", async () => {
    // each → error.message, and get_invitation("a1") unchanged afterwards
    // invitee "zz"                                  → "Unknown invitation"
    // answers null, answers []                      → "Answers must be an object"
    // { reception: 1, "open-house": 1, "ring-ceremony": 1 } → "Answer given for an event not on this invitation"
    // note of 501 chars                             → "Note is longer than 500 characters"
    // { reception: 1 }                              → "Missing answer for open-house"
    // { reception: "2", "open-house": 0 }           → "Missing answer for reception"
    // { reception: 3, "open-house": 0 }, 1.5, -1    → "Answer for reception must be a whole number from 0 to 2"
  });
  test("submit_rsvp upserts one answer per invitation and saves the note", ...);
    // submit twice for a1 → report has exactly 2 rows for a1 with the second answers; note null → ""
  test("rsvp_report sorts by lowercase name, then event order", ...);
    // first rows: Abe Jordana/reception, Casey Rivers/reception, Jordan and Sam Rivers/reception, .../open-house
    // row keys: invitee_id, name, note, event, seats, coming, updated_at; coming null until answered
  test("two clients on one storage see each other's writes", ...);  // Review Focus 4
  test("storage that throws falls back to memory", ...);              // Review Focus 1
  test("corrupt JSON or another version reseeds", ...);               // Review Focus 2
  test("resetDemo restores the seed", ...);
  test("unknown function returns an error", ...);
  test("SEED meets the demo rules", () => {
    // ≥ 12 invitees; two invitees share a last word; one name has a word of 7+ letters;
    // seats cover 1..5; some answered and some unanswered invitations;
    // every invitation event is one of the three slugs; no invitee name contains "Ellis" or "Whitaker"
  });
  ```
- [ ] **Step 2: Run** `node --test tests/demo-db.test.mjs`. Expected: FAIL, cannot find module `demo-db.js`.
- [ ] **Step 3: Implement `demo-db.js` and `demo-seed.js`.** A plain two-row dynamic-programming `levenshtein`. Sort names with `<` on the raw strings (matches the SQL's `order by s.name` for ASCII seed data). `updated_at` is `new Date().toISOString()`. Seed: about 12 fictional households built to pass the last test. Top comment in `demo-db.js`: "In-browser stand-in for the source repo's database functions (snapshot cae2b15). Same rules, fictional data."
- [ ] **Step 4: Run** `node --test tests/demo-db.test.mjs`. Expected: all PASS.
- [ ] **Step 5: Commit** both modules and the test → `feat: add in-browser fake database for the RSVP demo`.

### Task 3: Copy and scrub the demo pages

**Files:**
- Create under `projects/wedding-rsvp/demo/`: `rsvp.html`, `dashboard/index.html`, `css/styles.css`, `css/demo.css`, `js/apply-wedding-config.js`, `js/site-header.js`, `js/rsvp-app.js`, `js/dashboard.js`, `js/rsvp-model.js`, `js/wedding-config.js`, `js/supabase-config.js`, and `images/` with only `path.webp`, `lavender-meadow.webp`, `wax-seal.svg`, `frame-corners.svg`, `divider.svg`, `torn-edge.svg`, `crest.svg`
- Test: `tests/demo-rsvp-model.test.mjs`

**Interfaces:**
- Consumes: `createClient` from `./demo-db.js` (Task 2).
- Produces: the two demo URLs `/projects/wedding-rsvp/demo/rsvp.html` and `/projects/wedding-rsvp/demo/dashboard/`.

- [ ] **Step 1: Port the source's `tests/rsvp-model.test.mjs`** to `tests/demo-rsvp-model.test.mjs`, importing from the demo's `js/rsvp-model.js`. Change only the first test's expected event names to the fictional config's names.
- [ ] **Step 2: Run** `node --test tests/demo-rsvp-model.test.mjs`. Expected: FAIL, module not found.
- [ ] **Step 3: Copy the files from the snapshot**, renaming the source's dashboard folder to `dashboard/` and `rsvp-check.js` to `dashboard.js`.
- [ ] **Step 4: Make these edits and no others:**
  1. `rsvp-app.js` and `dashboard.js`: replace the `esm.sh` import line with `import { createClient } from "./demo-db.js";`.
  2. `supabase-config.js`: `SUPABASE_URL = "https://demo.invalid"`, `SUPABASE_ANON_KEY = "demo-only-not-a-real-key"`, with a comment that nothing is contacted.
  3. `wedding-config.js`: the fictional couple and 2027 dates; venue `name` fields invented, all address fields empty; `rsvp.deadline` in 2027; `city` invented. Keep slugs, `rsvp`, and `primary` flags. Drop `info` and registry content that no demo page renders, if `apply-wedding-config.js` tolerates it missing; otherwise make it generic.
  4. Both pages: `<title>` to `Rowan & Sage | RSVP` and `Rowan & Sage | Dashboard`; crest `<tspan>`s to R and S; footer names to the config's `footerNames`; replace the `<a class="seal" …>` with `<span class="seal">`; remove the `<nav>`; add `<meta name="robots" content="noindex">`, `<link rel="stylesheet" href="…/css/demo.css">`, and `<p class="demo-note">Demo with fictional guests. Answers stay in this browser.</p>` as the first child of `<main>`.
  5. `rsvp-app.js` messages: in the three messages that name a contact person, the name becomes "the couple".
  6. `css/styles.css` line 2 comment: "Wedding RSVP demo — site styles." Rename every dashboard-name class to `dashboard…`; same for `id`s in `dashboard/index.html` and selectors in `dashboard.js`.
  7. `images/crest.svg`: initials R&S.
  8. `css/demo.css`: style `.demo-note` only (small, centered, readable on the page background).
- [ ] **Step 5: Run** `node --test tests/` and `python tests/check_site.py`. Expected: all Node tests PASS; every site check PASSes, including `demo`.
- [ ] **Step 6: Run** `git grep -n -i -e esm.sh -e supabase.co -- projects`, then search `projects/` for the source's dashboard folder name. Expected: no output from either.
- [ ] **Step 7: Commit** → `feat: add wedding RSVP demo on fictional data`.

### Task 4: Window component, case study window, and home badge

**Files:**
- Create: `js/window.js`
- Modify: `style.css`, `projects/wedding-rsvp/index.html`, `index.html`, `tests/check_site.py`

**Interfaces:**
- Consumes: the two demo URLs (Task 3), `STORAGE_KEY` value `wedding-rsvp-demo-v1` (Task 2).
- Produces: window markup, as `section#demo` placed right after `section#header`:
  - `.window[data-storage-key="wedding-rsvp-demo-v1"]` holds:
    - `.window-title`: "Wedding RSVP · live demo" and `<span class="window-buttons" aria-hidden="true">`.
    - `.window-tabs[role=tablist][aria-label="Demo views"]` with two `<a role="tab" target="wedding-demo">` links: **Guest view** → `/projects/wedding-rsvp/demo/rsvp.html` and **Couple's view** → `/projects/wedding-rsvp/demo/dashboard/`.
    - `<iframe class="window-frame" name="wedding-demo" title="Wedding RSVP demo, guest view" src="/projects/wedding-rsvp/demo/rsvp.html">`.
  - `.window-actions` with `<a class="btn" data-window-open target="_blank" rel="noopener">Open full screen ↗</a>` and `<button class="btn" type="button" data-window-reset hidden>Reset demo</button>`.
  - `js/window.js` (loaded with `<script type="module" src="/js/window.js">`) enhances every `.window`:
    - Sets `aria-selected` on the tabs, plus arrow-key and Home/End movement between them.
    - Updates the `iframe` `title` and the **Open full screen** `href` to the shown view.
    - Un-hides **Reset demo**. On click it removes `data-storage-key` from `localStorage` and reloads the `iframe`.
  - Without JS, the tab links load into the frame through `target`.

- [ ] **Step 1: Add `check_windows()` to `check_site.py`.** Fails unless:
  - `projects/wedding-rsvp/index.html` has `section#demo` directly after `section#header`.
  - That section contains an `iframe` with a `title` and a `src` that resolves.
  - It has tab links to both demo URLs, `[data-window-open]`, and `[data-window-reset]`.
  - The home page's wedding card has a `.marker` reading "Live demo".

  Also extend `check_links()` to resolve `iframe` `src`, if it doesn't already.
- [ ] **Step 2: Run** `python tests/check_site.py`. Expected: `FAIL windows`.
- [ ] **Step 3: Add the markup, the home badge, and the window styles.** The styles go in `style.css` and use only theme tokens:
  - `.window`: `--border-thick` solid `--main`, `--radius-lg`, `--shadow-lg`.
  - Title bar: `--main` fill with `--surface` text at weight 800.
  - Tabs: `--soft` fill, `--border` bottom border in `--deep`, and a `--surface` fill on the selected tab.
  - `iframe`: full width, no border. Choose heights per breakpoint so the guest form fits without inner scrolling at 1280 px.
- [ ] **Step 4: Write `js/window.js`** to the interface above.
- [ ] **Step 5: Run** `python tests/check_site.py`. Expected: every check PASSes.
- [ ] **Step 6: Commit** → `feat: add project window with the wedding RSVP demo`.

### Task 5: End-to-end and responsive checks

**Files:**
- Create: `tests/demo_e2e.py`
- Modify: `tests/screenshots.py`

- [ ] **Step 1: Write `tests/demo_e2e.py`** (usage: `python tests/demo_e2e.py http://localhost:8000`). Run it in Playwright Chromium against `/projects/wedding-rsvp/`, failing on any console error. It asserts these steps in order:
  1. In the frame, search a seed household's long name with one typo. Its RSVP form opens.
  2. Search the shared last name. The choose list shows two or more entries.
  3. Pick one, answer every event, enter the note `<b>x</b>`, and send. "Your RSVP is saved" appears.
  4. Click **Couple's view**. That household shows its new answers, and the note renders as the literal text `<b>x</b>` (Review Focus 3).
  5. The **Open full screen** `href` now ends in `/demo/dashboard/`.
  6. Click **Reset demo**. The household's answers return to their seed values.
  7. Arrow keys move focus between the tabs.
- [ ] **Step 2: Run it** with a static server at the repo root (`python -m http.server 8000`) and `~/workspaces/career/.venv/Scripts/python tests/demo_e2e.py http://localhost:8000`. Expected: PASS. Fix the code, not the test, if it fails.
- [ ] **Step 3: Extend `PAGES` in `tests/screenshots.py`** with `demo-rsvp: /projects/wedding-rsvp/demo/rsvp.html` and `demo-dashboard: /projects/wedding-rsvp/demo/dashboard/`. Run it. Expected: no horizontal scroll at 375, 768, or 1280 on any page, including the case study's window (Review Focus 5). Read the case study and demo screenshots, and fix anything clipped or overlapping.
- [ ] **Step 4: Commit** → `test: add RSVP demo end-to-end and screenshot coverage`.

### Task 6: Case study rewrite, review gate, and handoff

**Files:**
- Modify: `projects/wedding-rsvp/index.html`

- [ ] **Step 1: Rewrite `#problem`, `#built`, `#hard-part`, and add `#results`** from the source snapshot. Cover:
  - Per-event RSVPs with seat counts (0 means No).
  - The typo-tolerant name search with its rules.
  - Security-definer functions behind row-level security with no table access, and the CSV-to-SQL import script with its tests.
  - The Node tests of the RSVP model.

  Update the `#built` diagram to match. Update `.tags` from the source's stack. Keep the November 3 rules: no couple names, no live site or repo link, no hosted database details, no dashboard path.
- [ ] **Step 2: Run** `python tests/check_site.py`, `node --test tests/`, and `demo_e2e.py`. Expected: all PASS.
- [ ] **Step 3: Confirm untouched files.** `git diff main --stat -- computeit geogebra api vercel.json '*.woff*' mateo*.jpg` prints nothing.
- [ ] **Step 4: Commit** → `content: rewrite wedding case study from current source`.
- [ ] **Step 5: Review gate.** Give Matthew the new case study text with a claims ledger (each claim → file and line in the source repo), plus screenshots of the window at 375 and 1280 px. Apply his edits, rerun Step 2, and commit. Do not push before he approves.
- [ ] **Step 6: Finish the branch** with superpowers:finishing-a-development-branch. Pushing and merging each need Matthew's go-ahead. After a merge, check that `/projects/wedding-rsvp/demo/rsvp.html` returns 200 with the `noindex` meta, and that `/docs/` still returns 404.
