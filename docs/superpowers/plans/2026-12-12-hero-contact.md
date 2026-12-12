# Hero Pitch, Contact Strip, and Link Previews Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Put a job-hunting pitch and four contact buttons in the home page hero, publish a phone-free résumé, and give every portfolio page a link preview card and favicon.

**Architecture:** Static HTML and CSS edits to `index.html`, `style.css`, and the six case study pages. A one-off Playwright script renders the preview card PNG from a small HTML file. `tests/check_site.py` gains three checks.

**Tech Stack:** Plain HTML and CSS. Python stdlib `tests/check_site.py`, plus `pdftotext` (on this machine at `/mingw64/bin/pdftotext`) for the résumé scan. Playwright in `~/workspaces/career/.venv` for rendering and screenshots.

**Spec:** `docs/superpowers/specs/2026-12-12-hero-contact-design.md` (approved December 12, 2026).

## Global Constraints

- Branch `hero-contact`. Do not push or merge without Matthew's go-ahead; merging `main` and pushing publishes `mateojamez.com`.
- Pitch copy, exactly:
  - Line 1: `Software developer · M.S. in Computer Science, Arizona State University, December 2026`
  - Line 2: `Open to software developer and engineer roles in the Phoenix area or remote, starting January 2027.`
- Button labels and targets, in this order: **Résumé** → `/resume.pdf`; **LinkedIn** → `https://www.linkedin.com/in/matthew-rajewski-9422a3261/`; **GitHub** → `https://github.com/mateojamez/`; **Email** → `mailto:matthewjrajewski@gmail.com`.
- No phone number anywhere on the site, the résumé PDF included.
- Canonical and `og:url` values are `https://mateojamez.com/` and `https://mateojamez.com/projects/<slug>/`. Never `www.` (the banned scan treats any `*.mateojamez.com` as a subdomain).
- Styles use only theme tokens from `themes/tech.css`.
- No preview tags on `projects/*/demo/` pages.

## Review Focus

1. **Phone width (375 px):** the four buttons wrap without horizontal scroll and the hero still shows them before the featured project. Covered in Task 3, Step 2.
2. **Résumé carries the phone number or another private detail:** `check_resume` scans the PDF text with the banned scan. Task 3.
3. **Wrong or missing preview image path:** `check_previews` resolves the `og:image` path to a file in the repo. Task 2.
4. **Keyboard users:** each new button gets the existing visible focus ring. The home page Tab test in `tests/screenshots.py` already asserts every link has an outline; Task 3, Step 2 reruns it.
5. **Résumé missing at deploy time:** `check_resume` fails if `resume.pdf` is absent, so the **Résumé** button never ships broken. Task 3.

---

### Task 1: Hero pitch and contact strip

**Files:**
- Modify: `index.html` (inside `section#hero`, after the `<h1>`), `style.css`, `tests/check_site.py` (`check_home`, `EXTERNAL_OK` unchanged: `github.com/mateojamez/` and `linkedin.com` are already allowed)

**Interfaces:**
- Produces: in `#hero`, `<p class="pitch">` holding line 1 and line 2 (line 2 in its own `<span class="availability">`), then `<ul class="contact-strip" aria-label="Contact">` with four `<li><a class="btn" href="…">` in the order above. The old `<p>Software developer</p>` is replaced by the pitch.

- [ ] **Step 1: Extend `check_home()`** to fail unless `#hero` has a `.pitch` whose text contains both pitch lines, and a `.contact-strip` whose `a` hrefs equal, in order, `["/resume.pdf", "https://www.linkedin.com/in/matthew-rajewski-9422a3261/", "https://github.com/mateojamez/", "mailto:matthewjrajewski@gmail.com"]`, and the `.contact-strip` appears in `raw` before the feature card's `/projects/receiptshield/` link.
- [ ] **Step 2: Run** `python tests/check_site.py`. Expected: `FAIL home` (no pitch or strip).
- [ ] **Step 3: Add the markup and styles.** `.contact-strip`: flex, `flex-wrap: wrap`, gap, no list bullets, no padding. `.pitch` and `.availability`: availability on its own line, weight 600.
- [ ] **Step 4: Run** `python tests/check_site.py`. Expected: every check PASSes except `links` on `/resume.pdf` (target added in Task 3).
- [ ] **Step 5: Commit** `index.html style.css tests/check_site.py` → `feat: add pitch and contact strip to the home hero`.

### Task 2: Link previews and favicon

**Files:**
- Create: `img/favicon.svg`, `img/og-card.html` (source for the card), `img/og-card.png` (1200 × 630), `tests/render_og.py`
- Modify: `index.html`, `projects/*/index.html` (six pages), `tests/check_site.py`

**Interfaces:**
- Produces in each of the seven pages' `<head>`: `<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">`, `<link rel="canonical" href="URL">`, and `<meta property="og:…">` for `title`, `description`, `image` (`https://mateojamez.com/img/og-card.png`), `url` (same as canonical), `type` (`website`), plus `<meta name="twitter:card" content="summary_large_image">`. `og:title` equals the page `<title>`; `og:description` equals the page's `meta name="description"`.

- [ ] **Step 1: Add `check_previews()`** to `CHECKS`. For each page in `pages()` it fails unless: the icon link is present and its file resolves; canonical equals `https://mateojamez.com/` for `index.html` and `https://mateojamez.com/projects/<slug>/` for case studies; `og:url` equals canonical; `og:title` equals `<title>` text; `og:description` equals the description meta; `og:image` starts with `https://mateojamez.com/` and the path after it resolves to a file; `og:type` and `twitter:card` are present. Add `"mateojamez.com/"` to `EXTERNAL_OK` so the canonical `href` passes `check_links`.
- [ ] **Step 2: Run** `python tests/check_site.py`. Expected: `FAIL previews` on all seven pages.
- [ ] **Step 3: Make the card and favicon.** `img/og-card.html`: 1200 × 630, `--bg` page, a `.box`-style panel with `--border-thick` `--main` border and `--shadow-lg`, the name at weight 800 in `--deep`, both pitch lines, and `mateojamez.com` in `--main-text`; link `/themes/tech.css` for tokens. `tests/render_og.py BASE_URL` opens `BASE_URL/img/og-card.html` at 1200 × 630 and saves `img/og-card.png`. `img/favicon.svg`: "MR" in weight 800 `--surface` (`#ffffff`) on a `--main` (`#2f6bff`) rounded square, colors written as literals since SVG favicons can't read CSS variables.
- [ ] **Step 4: Render** with `python -m http.server 8000` running and `~/workspaces/career/.venv/Scripts/python tests/render_og.py http://localhost:8000`. Read `img/og-card.png` and confirm the text isn't clipped.
- [ ] **Step 5: Add the head tags** to all seven pages.
- [ ] **Step 6: Run** `python tests/check_site.py`. Expected: `previews` PASSes; only the `/resume.pdf` link still fails.
- [ ] **Step 7: Commit** → `feat: add link previews and favicon to portfolio pages`.

### Task 3: Résumé, responsive check, review gate, and handoff

**Files:**
- Create: `resume.pdf` (from Matthew's file)
- Modify: `tests/check_site.py`

- [ ] **Step 1: Add `check_resume()`** to `CHECKS`. Fails if `resume.pdf` is missing, if `pdftotext` isn't on `PATH` ("install pdftotext to scan the résumé"), or if `scan_banned(text, "resume.pdf", literals)` on `pdftotext resume.pdf -` output returns errors. Run it before copying the file in. Expected: `FAIL resume: resume.pdf is missing`.
- [ ] **Step 2: Copy Matthew's résumé** to `resume.pdf`. If `check_resume` fails on the phone number or a banned literal, stop and ask Matthew for a version without it; never edit his PDF. Then run `python tests/check_site.py` (expected: all PASS) and, with the server running, `~/workspaces/career/.venv/Scripts/python tests/screenshots.py http://localhost:8000` (expected: all PASS, Tab test included). Read `home-375.png` and `home-1280.png`: the buttons sit above the featured project and nothing overlaps.
- [ ] **Step 3: Commit** `resume.pdf tests/check_site.py` → `feat: publish résumé and check it for private details`.
- [ ] **Step 4: Review gate.** Show Matthew the hero at 375 and 1280 px and the preview card. Apply his edits, rerun Step 2's commands, commit. Do not push before he approves.
- [ ] **Step 5: Finish the branch** with superpowers:finishing-a-development-branch. After a merge and push, check that `https://mateojamez.com/resume.pdf` and `https://mateojamez.com/img/og-card.png` return 200 and the home page HTML contains `og:image`.
