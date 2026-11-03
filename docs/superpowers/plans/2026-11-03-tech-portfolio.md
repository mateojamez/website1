# Tech Portfolio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the `website1` placeholder with Matthew's portfolio: a themed home page and six case study pages in the Slate & Electric tech theme.

**Architecture:** Static HTML and CSS served by Vercel. `style.css` holds layout and reads only CSS custom properties; `themes/tech.css` defines those properties under `[data-theme="tech"]`. Every page sets `<html lang="en" data-theme="tech">`. A stdlib Python check script (`tests/check_site.py`) is the test suite: structure, links, tokens-only CSS, contrast, and a privacy scan.

**Tech Stack:** HTML5, CSS (custom properties, grid, flexbox), Lexend from Google Fonts (weights 400, 600, 800), inline SVG. Tests: Python 3.10 stdlib. Screenshots: Playwright from the career venv (`~/workspaces/career/.venv/Scripts/python`).

**Spec:** `docs/superpowers/specs/2026-11-03-tech-portfolio-design.md`. Source folder paths: `docs/superpowers/sources.local.md` (gitignored).

## Global Constraints

- No framework, build step, or package manager for the site. No JavaScript this round (the theme is a static attribute; three nav links fit at 375 px, so no toggle).
- Do not modify `computeit/`, `geogebra/`, the Fredoka files, or the existing images. They don't depend on `style.css` (checked).
- Internal links and asset paths are root-absolute (`/style.css`, `/projects/homelab/`, `/#projects`). Pages are tested through a local server, not `file://`.
- Nav on every page: Home → `/`, Projects → `/#projects`, About → `/#about`.
- Case study URLs: `/projects/<slug>/index.html`, slugs `receiptshield`, `homelab`, `wedding-rsvp`, `connexpay`, `musicmatcher`, `mts-automation`.
- Tokens (in `themes/tech.css`): `--bg:#eef1f5; --surface:#ffffff; --ink:#20262e; --deep:#151a21; --main:#2f6bff; --accent:#ffb020; --soft:#dfe8ff; --soft2:#ffeccc; --font:'Lexend', system-ui, sans-serif`, plus radius, border, shadow, and pattern tokens defined in Task 1.
- `style.css` contains no hex, `rgb(`, `hsl(`, or named colors. Only `var(--…)`, `transparent`, `currentColor`, and `color-mix()` of tokens.
- Contrast ≥ 4.5:1 for body text. Electric blue text appears only on `--surface` (it is 4.5:1 on white, about 4.0:1 on `--bg`). Amber is a fill behind `--deep` text, never text on a light background.
- **Every claim traces to `master.md` or the project's own folder.** Nothing marked `(unverified)` in `master.md` unless the repo shows it. ReceiptShield credits only `master.md` and commits Matthew authored.
- **Never on the site:** the excluded ConnexPay item (see `master.md`); the wedding couple's names, live site, repo, screenshots, database details, or dashboard path; home lab IPs, hostnames, subdomains, ports, internet exposure, MAC addresses, backup locations, or keys; employer code or screenshots; a phone number; anything that reads as a specific game or brand.
- No screenshots of projects. One inline SVG diagram per case study. Drop a section that no source supports instead of padding it.
- Links out only to repos Matthew owns and that are safe to show. None for ReceiptShield (teammate's repo) or the wedding project.
- Commit after each task on `portfolio-tech-theme`. **Do not push** until Matthew has reviewed every case study's text (Task 7). Never touch `main`.

## Review Focus

1. **A banned string in a non-visible spot** (alt text, `title`, `<meta>`, an SVG label, an HTML comment). The privacy scan reads raw file text, not rendered text. Test: `check_banned` in Task 1 scans a fixture HTML comment.
2. **Horizontal scroll at 375 px** from a long word, tag row, or SVG with a fixed width. Test: the Task 7 screenshot script asserts `scrollWidth <= innerWidth` on every page at 375, 768, and 1280 px.
3. **A case study opened without its trailing slash** (`/projects/homelab`) breaking relative links. Test: `check_links` in Task 1 rejects any relative `href` or `src`.
4. **`/#projects` or `/#about` landing under the fixed nav.** Test: `check_css` in Task 1 requires `scroll-margin-top` in `style.css`.
5. **Keyboard users losing focus on cards and buttons.** Test: `check_css` requires a `:focus-visible` rule, and Task 7 tabs through the home page in the screenshot run.

---

### Task 1: Check script and theme foundation

**Files:**
- Create: `tests/check_site.py`, `tests/banned.local.txt` (gitignored), `themes/tech.css`, `.vercelignore`
- Modify: `.gitignore`, `style.css` (full rewrite to base styles only)

**Interfaces:**
- Produces: `python tests/check_site.py` → prints `PASS name` or `FAIL name: detail` per check, exits 0 only when all pass. Checks are functions `check_<name>() -> list[str]` (list of error strings) registered in a `CHECKS` list. Pages are found with `glob('index.html')` + `glob('projects/*/index.html')`; `computeit/` and `geogebra/` are excluded everywhere.
- Produces tokens: the color and font tokens in Global Constraints, plus `--radius-lg:18px; --radius-md:14px; --radius-pill:999px; --border-thick:8px; --border:3px; --shadow-lg:8px 8px 0 var(--deep); --shadow-sm:4px 4px 0 var(--main); --shadow-sm-deep:4px 4px 0 var(--deep); --pattern-dots` (radial-gradient dot grid, 14px) `; --pattern-circuit` (abstract trace pattern built from linear gradients or an inline SVG data URI using token-matching colors).

- [ ] **Step 1: Ignore local and generated files.** Append to `.gitignore`: `tests/*.local.txt` and `tests/screenshots/`. Create `.vercelignore` with `docs/`, `tests/`, `.superpowers/`, `*.local.*`.

- [ ] **Step 2: Fill `tests/banned.local.txt`.** One case-insensitive literal per line, `#` lines are comments. Include: the couple's first and last names and the wedding domain (from the wedding folder's files), every hostname, subdomain, and private VPN network name in `~/workspaces/homelab/CLAUDE.md`, the ConnexPay internal names `master.md` doesn't state, and Matthew's phone number from `master.md`. Confirm with `git check-ignore tests/banned.local.txt` (prints the path).

- [ ] **Step 3: Write `tests/check_site.py` with these checks**, each failing against the current site:
  - `check_theme_attr`: every page's `<html>` has `data-theme="tech"` and `lang="en"`, and links `/style.css` and `/themes/tech.css`.
  - `check_nav`: every page has a `<nav>` whose links are exactly `/`, `/#projects`, `/#about`, in that order.
  - `check_links`: every `href`/`src` starts with `/`, `#`, `https://`, or `mailto:`; every root-absolute one resolves to a file (`/x/` → `x/index.html`); every `/#id` and `#id` matches an `id` on the target page. Allowed external hosts: `fonts.googleapis.com`, `fonts.gstatic.com`, `github.com/mateojamez/`, `linkedin.com`.
  - `check_images`: every `<img>` has non-empty `alt`; decorative images use `alt=""` with `aria-hidden="true"`.
  - `check_css`: `style.css` has no color literal (regex for `#[0-9a-fA-F]{3,8}\b`, `rgba?\(`, `hsla?\(`, and named colors `white|black|red|blue|gray|grey`); contains `scroll-margin-top` and `:focus-visible`. `themes/tech.css` defines every token named in Interfaces under `[data-theme="tech"]`.
  - `check_contrast`: parse the hex tokens from `themes/tech.css` and assert WCAG ratio ≥ 4.5 for `ink/bg`, `ink/surface`, `ink/soft`, `ink/soft2`, `deep/accent`, `main/surface`. `main/bg` is below 4.5, so blue text sits only on surface-filled elements (`.nav`, inside `.box`). The script can't see computed backgrounds, so this one is checked by eye in Task 7's screenshots.
  - `check_banned`: reads raw text of every page, `style.css`, `themes/tech.css`, and any `.svg`. Fails on any literal from `banned.local.txt` (fails loudly if that file is missing or has fewer than five entries), IPv4 `\b\d{1,3}(\.\d{1,3}){3}\b`, MAC `([0-9a-f]{2}[:-]){5}[0-9a-f]{2}`, phone `\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}`, `localhost`, `\.(lan|local|internal|ts\.net)\b`, and any `[a-z0-9-]+\.mateojamez\.com`.
  - `check_case_studies`: for each slug page, sections are `<section id=…>` in this order, any of them may be absent except header and links: `header`, `problem`, `built`, `hard-part`, `results`, `links`. Header has `<h1>`, `.role`, `.dates`, and a `.tags` list. If `built` exists it contains exactly one inline `<svg>` with `role="img"` and an `aria-label` or `<title>`. `links` contains an `<a href="/#projects">` with text `Back to projects`. No `<img>` on case study pages.
  - `check_home`: `index.html` has, in order, `#hero` (with an `<h2>`, a feature card linking `/projects/receiptshield/`, and `mateo.jpg`), `#about`, the Featured Projects label, and `#projects` with exactly five `.card` links to the other five slugs in spec order: homelab, wedding-rsvp, connexpay, musicmatcher, mts-automation.
  - Self-test: `python tests/check_site.py --selftest` runs `check_banned` against an in-memory string `<!-- 10.0.0.1 -->` and asserts it fails, so comments are scanned.

- [ ] **Step 4: Run it.** `python tests/check_site.py` → FAIL on most checks (no theme, old nav, old CSS). `python tests/check_site.py --selftest` → PASS.

- [ ] **Step 5: Write `themes/tech.css`** with the tokens and the Google Fonts `@import` for Lexend 400/600/800 (or a `<link>` in each page; pick one and use it everywhere).

- [ ] **Step 6: Rewrite `style.css`** as base styles only: reset, `body` (background `--bg`, color `--ink`, font `--font`, `background-image` none), headings (weight 800, color `--deep`), `.box` (surface fill, `--border-thick` solid `--main`, `--radius-lg`, `--shadow-lg`, centered, `max-width: 1100px`, `width: calc(100% - 32px)`), fixed pill `.nav` (surface fill, blue border and text, `--shadow-sm`), `.btn` (accent fill, deep text and border, `--shadow-sm-deep`, pressed state moves 2px), `.tag` (pill, accent fill, deep text), `:focus-visible` outline 3px `--deep` with offset, and `[id] { scroll-margin-top: … }` sized to the nav. Layout for specific pages comes in Tasks 2 and 3.

- [ ] **Step 7: Run checks.** `check_css` and `check_contrast` PASS. Others still FAIL (pages not built). `git status` shows `banned.local.txt` absent.

- [ ] **Step 8: Commit.** `git add .gitignore .vercelignore style.css themes tests/check_site.py` → `feat: add tech theme tokens, base styles, and site checks`.

### Task 2: Home page

**Files:**
- Modify: `index.html` (full rewrite), `style.css` (home sections)
- Create (only if `mateo.jpg` is over 300 KB): `img/mateo-hero.jpg`, at most 1200 px wide

**Interfaces:**
- Consumes: tokens and `.box`, `.nav`, `.btn`, `.tag` from Task 1.
- Produces: section ids `hero`, `about`, `projects` (Task 3's back button targets `/#projects`); `.card` markup that Task 3 reuses for nothing else.

- [ ] **Step 1: Run** `python tests/check_site.py` → `check_home` FAILs. Note that `check_links` will also fail for the five project URLs until Task 3; that is expected here.

- [ ] **Step 2: Rewrite `index.html`.** One `<body>` (the current file has five). `<title>Matthew Rajewski · Developer</title>`, a real `<meta name="description">`. Sections, each a `.box`:
  1. `<nav class="nav">` with the three links.
  2. `#hero`: split grid. Left: `<h2>Latest project</h2>`, a `.feature` card (dot pattern on `--soft`) with ReceiptShield's title, one-sentence summary from `master.md`, three or four `.tag`s, and a `.btn` "Read the case study →" to `/projects/receiptshield/`. Right: Matthew's photo, rounded, blue border, `alt="Matthew Rajewski"`.
  3. `#about`: three columns. Side panels are decorative `<div aria-hidden="true">` with `--pattern-circuit`. Middle: `<h2>About me</h2>` and two to four sentences. Start from the current text ("developer from Mesa, Arizona…") and add only what `master.md` supports (school, focus). Add a contact line: email from `master.md` and `github.com/mateojamez`. No phone.
  4. Label box: `<h2>Featured projects</h2>`.
  5. `#projects`: five `<a class="card">` cards, each with title, one line from the spec's project table rewritten for a visitor, and a "Team" or "Internship" marker where it applies. Alternate `--soft` and `--soft2` fills.

- [ ] **Step 3: Add home layout to `style.css`.** Hero grid `1.15fr .85fr`, stacking under 720 px with the photo after the text. About grid `1fr 3fr 1fr`, side panels hidden under 720 px. Project grid: 3 columns ≥ 1000 px with the second row of two centered, 2 columns 600–999 px, 1 column below. Cards lift 2px with a larger shadow on hover and `:focus-visible`.

- [ ] **Step 4: Run** `python tests/check_site.py` → `check_home`, `check_nav`, `check_theme_attr`, `check_images`, `check_banned`, `check_css`, `check_contrast` PASS; `check_links` fails only on the five `/projects/*` URLs.

- [ ] **Step 5: Commit** `index.html style.css` (and `img/` if created) → `feat: rebuild home page in tech theme`.

### Task 3: Case study template and six page shells

**Files:**
- Create: `projects/<slug>/index.html` for all six slugs
- Modify: `style.css` (case study layout and diagram styles)

**Interfaces:**
- Consumes: section ids from Task 2.
- Produces the page skeleton Tasks 4–6 fill: `<main class="case">` containing `<section id="header" class="box">` (`<h1>`, `<p class="summary">`, `<p class="role">`, `<p class="dates">`, `<ul class="tags">`), then optional `problem`, `built`, `hard-part`, `results` boxes, then `<section id="links" class="box">` with the back button. Diagram classes: `.diagram` (wrapper, `max-width:100%`), and SVG elements styled through classes `.node` (fill `--soft`, stroke `--main`), `.node-alt` (fill `--soft2`, stroke `--deep`), `.edge` (stroke `--deep`), `.label` (fill `--ink`, font `--font`). SVGs use `viewBox` and `width="100%"`, no fixed pixel width, and no color attributes.

- [ ] **Step 1: Run** `check_case_studies` → FAIL (no pages).

- [ ] **Step 2: Create the six pages** with the shared `<head>`, nav, header (name, a placeholder-free summary, role, dates, tags from `master.md`), and links section with `<a class="btn" href="/#projects">Back to projects</a>`. `<title>` is `<Project> · Matthew Rajewski`. Header for ReceiptShield states it's a team capstone and the team size from `master.md`.

- [ ] **Step 3: Add case study styles.** Single column `max-width: 820px`, readable line length, section headings, diagram styles.

- [ ] **Step 4: Run** `python tests/check_site.py` → every check PASS.

- [ ] **Step 5: Commit** `projects style.css` → `feat: add case study template and page shells`.

### Tasks 4–6: Case study content

Each content task follows the same steps per page. Per page:

1. Read the sources (paths in `docs/superpowers/sources.local.md`). For team repos, list Matthew's commits with `git log --author=<his git name or email> --oneline` and read only those diffs for his part.
2. Write a claims ledger entry in `docs/superpowers/claims.local.md` (gitignored by the `*.local.md` rule): each claim on the page → its source file, `master.md` line, or commit hash. A reviewer checks the page against this ledger.
3. Fill `problem`, `built` (prose plus one SVG of the real architecture), `hard-part`, and `results`. Drop any section the sources can't support.
4. Run `python tests/check_site.py` → all PASS.
5. Commit the page(s) only: `content: write <project> case study`.

#### Task 4: ReceiptShield and Wedding RSVP Platform

- ReceiptShield: describe only Matthew's part per `master.md` (Endless Moments entry) and his commits. Name the team and its size. Diagram: the receipt pipeline as far as his part touches it, labeled generically. No repo link.
- Wedding RSVP Platform: static multi-page site, RSVP by household with party lookup, idempotent per-guest upsert, private response view, and the earlier site as its predecessor. Hard part candidate: making repeat submissions safe (idempotent upsert per guest). Say "hosted database", never the provider's project details, table names, keys, or the dashboard path. No names, links, or screenshots. Add any new identifying literal you meet (venue, city, date) to `banned.local.txt` before writing.

#### Task 5: Home lab and MusicMatcher

- Home lab: Raspberry Pi Zero 2 W running a self-hosted mesh VPN coordinator, password manager, DNS ad-blocking, reverse proxy with internal TLS, CalDAV sync, print server, a custom dashboard with small Python APIs, and encrypted, restore-tested daily backups. Hard part: the August 4, 2026 outage diagnosis and recovery, described by cause and fix only. Generic names for everything; no addresses, hostnames, ports, exposure, or backup locations. Link `pi-dashboard` only if it's a public repo under `mateojamez` and contains none of the banned items (check with the banned list against its tracked files); otherwise no link.
- MusicMatcher: ASP.NET REST and SOAP services, Spotify and YouTube OAuth, role-based Member and Staff pages, from both MusicMatcher folders. Link the repo only if it's public under `mateojamez`, has no committed secrets (`git log -p | grep -i -E "secret|client_id|api[_-]?key"` reviewed by eye), and isn't a course submission Matthew can't share; if unsure, no link and note the question for Task 7.

#### Task 6: ConnexPay and MTS Painting

- Both from `master.md` only, no links, no code, no screenshots, no internal names beyond `master.md`.
- ConnexPay: .NET 9 payments backend and React portal internship. Hard part: the payment search API consolidation and the paired frontend release. The excluded ConnexPay item (see `master.md`) appears nowhere, including the claims ledger's public-facing text.
- MTS Painting: Power Automate desktop flows, SharePoint, Microsoft 365. Expect to drop `hard-part` or `results` if `master.md` doesn't support them.

### Task 7: Responsive check, review gate, and handoff

**Files:**
- Create: `tests/screenshots.py`

**Interfaces:**
- Consumes: every page from Tasks 2–6.

- [ ] **Step 1: Write `tests/screenshots.py`.** Takes a base URL. For each page and each width (375, 768, 1280), loads the page in Playwright Chromium, asserts `document.documentElement.scrollWidth <= window.innerWidth`, and saves `tests/screenshots/<page>-<width>.png`. On the home page at 1280, presses Tab through every link and asserts each focused element has a non-`none` computed `outline-style`.

- [ ] **Step 2: Run it.** In one shell: `python -m http.server 8000` from the repo root. In another: `~/workspaces/career/.venv/Scripts/python tests/screenshots.py http://localhost:8000` → all assertions pass. Read every screenshot and fix layout problems (overlap, clipped SVG labels, uneven cards). Rerun `python tests/check_site.py` after any fix.

- [ ] **Step 3: Confirm untouched files.** `git diff main --stat -- computeit geogebra '*.woff*' '*.jpg'` prints nothing (except `img/mateo-hero.jpg` if added).

- [ ] **Step 4: Commit** `tests/screenshots.py` and any fixes → `test: add responsive screenshot check`.

- [ ] **Step 5: Review gate.** Give Matthew each case study's text (and the home page copy) for review, with the claims ledger. Apply his edits, rerun both test scripts, commit. **Do not push** before he approves the text.

- [ ] **Step 6: Finish the branch.** After approval, use superpowers:finishing-a-development-branch. Pushing the branch and merging to `main` each need Matthew's go-ahead; merging publishes `mateojamez.com`. After a merge, check that `mateojamez.com/docs/` returns 404 (`.vercelignore` took effect) and that `/computeit/` and `/geogebra/` still load.
