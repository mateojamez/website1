# About Side Panels Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fill the two empty About side panels with icon tiles on an animated circuit trace. The left panel holds three facts about Matthew, and the right panel holds four technologies.

**Architecture:** Each `.side` panel holds two layers:
- An inline SVG layer for the trace and the moving pulse, stretched to the panel.
- Absolutely positioned HTML icon tiles (`.chip`), each with a CSS-only label pill drawn by `::after`.

There's no JavaScript. All animation lives in the existing `prefers-reduced-motion: no-preference` block of `style.css`.

**Tech Stack:** Static HTML and CSS, inline SVG, Python stdlib checker, Playwright (`~/workspaces/career/.venv`).

**Spec:** `docs/superpowers/specs/2026-12-15-about-panels-design.md`

## Global Constraints

- **Left panel labels, top to bottom, exact:**
  - `Mesa, Arizona`
  - `B.S. and M.S. in Computer Science, Arizona State University`
  - `Open to work, January 2027`
- **Left panel icons:** a map pin, a graduation cap, and a briefcase, as line icons (24×24, `stroke: currentColor`, `stroke-width: 2`, `fill: none`, round caps and joins). Use these path sets:
  - Pin: `<path d="M12 22s7-7.2 7-12.5A7 7 0 0 0 5 9.5C5 14.8 12 22 12 22z"/><circle cx="12" cy="9.5" r="2.5"/>`
  - Cap: `<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5M22 9v6"/>`
  - Briefcase: `<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>`
- **Right panel labels, top to bottom, exact:**
  - `C# and .NET`
  - `TypeScript and React`
  - `Python`
  - `SQL and PostgreSQL`
- **Right panel icons:**
  - Use Simple Icons (CC0) paths, `fill: currentColor`, for these slugs: `dotnet`, `typescript`, `python`, and `postgresql`.
  - Fetch them from `https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/<slug>.svg`, and record the resolved version in an HTML comment above the panel.
  - If a slug isn't available, use a text badge instead (`C#`, `TS`, `Py`, or `SQL`) in Lexend 800, 13 px.
  - Use no brand colors.
- **Colors:** theme tokens only. Icons use `color: var(--deep)`. Tiles use `--surface` with a `--main` border and a `4px 4px 0 var(--deep)` shadow. The pulse and flash use `--accent`. `style.css` must keep passing `check_css`, which allows no color literals.
- **Trace geometry:**
  - Both panels use SVG `viewBox="0 0 200 320"` and `preserveAspectRatio="none"`. Paths use `vector-effect: non-scaling-stroke`.
  - Left path: `M70 -10 L70 80 L70 120 L130 120 L130 160 L130 200 L70 200 L70 240 L70 330`.
  - Right path: `M130 -10 L130 64 L130 96 L70 96 L70 128 L70 160 L130 160 L130 192 L130 224 L70 224 L70 256 L70 330`.
  - Tiles are centered at the path's corner points, as a percentage of the viewBox:
    - Left: (70, 80), (130, 160), (70, 240).
    - Right: (130, 64), (70, 128), (130, 192), (70, 256).
    - For example, (70, 80) is `left: 35%; top: 25%`.
- **Trace look:** `stroke: color-mix(in srgb, var(--main) 45%, transparent)`, width 3, round caps and joins.
- **Pulse:**
  - A second copy of the path with `pathLength="600"` and `stroke: var(--accent)`, width 4, `stroke-dasharray: 18 600`.
  - Its `stroke-dashoffset` goes from 618 to 0 over 3.6 s, linear, looping forever.
  - The right panel's pulse has `animation-delay: -1.8s`.
- **Tile:**
  - 44×44 px, `border-radius: 12px`, `border: 3px solid var(--main)`, centered on its point with `translate(-50%, -50%)`.
  - **Flash:** the tile background goes `--surface` → `--accent` (at 4%) → `--surface` (at 14%) over 3.6 s, looping forever.
  - **Flash delays:** each tile's delay is `(k/(n+1) + offset) * 3.6s - 3.6s`. Here `k` is the tile's 1-based index, `n` is 3 or 4, `offset` is 0 on the left and 0.5 on the right, and the `+ offset` term wraps modulo 1. Set it with an inline `--d` custom property.
- **Hover:**
  - The tile moves to `translate(calc(-50% - 2px), calc(-50% - 2px))`.
  - The label pill is the `::after` with `content: attr(data-label)`, on `--deep` with `--surface` text, Lexend 600, 12 px, pill radius, `max-width: 200px`, and centered above the tile.
  - It fades in over 0.12 s.
  - The panel must not clip it: `.side { overflow: visible }`.
  - Hover-only effects go in `@media (hover: hover)` inside the motion block.
- **Reduced motion:** no pulse, no flash, and no hover lift. All of these live inside `@media (prefers-reduced-motion: no-preference)` (`check_motion` enforces this). With reduced motion, the label pill may still show on hover (an opacity change), but its fade transition must sit in the motion block.
- **Accessibility:** each `.side` keeps `aria-hidden="true"`. There are no focusable elements and no links in the panels.
- **Phones:** panels stay `display: none` under 720 px (the existing rule).
- **Spec deviation (ruled here):** the spec proposes `meet` scaling with SVG icons. This plan uses a stretched `none` trace with HTML tiles positioned by percentage. With `meet`, tile positions drift when the panel's aspect ratio changes, and the label pill can't escape the SVG's bounds.

## Review Focus

1. **The label pill on the outer edge of a panel at 1280 px.** The pill must stay readable and must not cause horizontal scroll. `screenshots.py` checks `scrollWidth` at 1280. The new test hovers the widest-label tile and asserts the pill's bounding box sits within the viewport.
2. **Reduced motion.** There must be no running pulse or flash. Existing case 1 asserts zero running animations with reduced motion, and it must still pass.
3. **Tile positions at other panel heights (768 to 1280 px widths).** Tiles must sit on the trace corners. This is a visual check in the screenshots at 768 and 1280, done by the implementer and reported.
4. **The infinite-animation count.** Case 3 changes from 2 to 11: the drift, the status dot, 2 pulses, and 7 tile flashes. Each target is asserted by class.
5. **Print.** Panels print as still icons. No new hide rules are added, so no change is needed. Existing case 8 must still pass.

---

### Task 1: Side panel icons, trace animation, and tests

**Files:**
- Modify: `index.html` (the two `.side` divs in `#about`)
- Modify: `style.css` (base `.side`, `.side-trace`, `.chip` rules, plus rules inside the motion block)
- Modify: `tests/check_site.py` (`check_home`)
- Modify: `tests/motion_e2e.py` (update case 3, add case 9)

**Interfaces:**
- Markup contract that the tests rely on:
  - `.side[aria-hidden="true"]` contains one `svg.side-trace` with `path.trace` and `path.pulse`, and the `.chip` elements.
  - Each `.chip` has `data-label` and an inline `--d` style, and contains one inline `svg` icon or a text badge.

- [ ] **Step 1: Write the failing tests.**
  - Extend `check_home` to return an error if any of these is true:
    - `#about` doesn't have exactly two `.side` children with `aria-hidden="true"`.
    - A `.side` lacks `svg.side-trace` containing `path.trace` and `path.pulse`.
    - The left `.side`'s `.chip` `data-label`s don't equal the left label list exactly, in order.
    - The right `.side`'s labels don't equal the right label list exactly, in order.
    - Any `.side` contains an `a`, a `button`, or a `tabindex`.
  - In `tests/motion_e2e.py`, change case 3 to expect 11 infinite animations, asserting by class:
    - one with target class `feature`;
    - one with target class `status-dot`;
    - two whose target is `path.pulse`;
    - seven whose target is `.chip`.
  - Add case 9 at 1280 × 900:
    - Hover the tile labeled `B.S. and M.S. in Computer Science, Arizona State University` and wait 300 ms.
    - Assert `getComputedStyle(chip, '::after').opacity === "1"`.
    - Assert the pill's estimated box (the tile rect, plus the `::after` computed width and height, centered above) lies within `0..innerWidth`.
    - Assert `document.documentElement.scrollWidth <= innerWidth`.

- [ ] **Step 2: Run the tests and watch them fail.**
  - `python tests/check_site.py`. Expected: `FAIL home` naming the missing `svg.side-trace` and the label lists. Every other check passes.
  - Serve with `python -m http.server 8000` in the background, then run `~/workspaces/career/.venv/Scripts/python tests/motion_e2e.py http://localhost:8000`.
  - Expected: case 3 fails (2 infinite animations, not 11) and case 9 fails (no tile). The other cases pass.

- [ ] **Step 3: Implement.**
  - Fetch the four Simple Icons SVGs, and copy only their `<path d>` into inline `<svg viewBox="0 0 24 24" fill="currentColor">` elements.
  - Write the markup and CSS to the Global Constraints.

- [ ] **Step 4: Run everything.**
  - `python tests/check_site.py`: all PASS.
  - `node --test tests/*.test.mjs`: 29 pass.
  - `motion_e2e.py`: 9 cases, `all assertions passed`.
  - `screenshots.py`: `all assertions passed`.
  - `demo_e2e.py`: passes.
  - Read `tests/screenshots/home-1280.png` and `home-768.png`, and report:
    - whether the tiles sit on the trace corners;
    - whether the pill and the panels look right;
    - whether the panels are hidden at 375.
  - Stop the server you started.

- [ ] **Step 5: Commit.**

```bash
git add index.html style.css tests/check_site.py tests/motion_e2e.py
git commit -m "feat: icon tiles and animated circuit trace in the About side panels"
```

- [ ] **Step 6: Review gate (controller).** Matthew views the panels locally before any push. Pushing `main` publishes the site and needs his go-ahead.
