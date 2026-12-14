# Home Page Motion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the home page feel alive: the hero snaps in on load, the rest of the home page snaps in as it scrolls into view, buttons and cards react to hover site-wide, the featured project's dot pattern drifts, and a green "open to work" light pulses.

**Architecture:** CSS keyframes and transitions in `style.css`, all inside one `@media (prefers-reduced-motion: no-preference)` block. One small deferred script, `js/motion.js`, loaded only on the home page, reveals `[data-reveal]` elements with an `IntersectionObserver`. A stdlib check in `tests/check_site.py` guards the rules, and a Playwright script checks real behavior in a browser.

**Tech Stack:** Static HTML and CSS, vanilla JavaScript (no library), Python 3 stdlib checker, Playwright (Python) in `~/workspaces/career/.venv`.

**Spec:** `docs/superpowers/specs/2026-12-14-home-motion-design.md`

## Global Constraints

- All colors come from theme tokens in `themes/tech.css`. `style.css` must stay free of hex, `rgb()`, `hsl()`, and named color literals (`check_css` enforces this).
- New token: `--ok: #22c55e;` in the `[data-theme="tech"]` block of `themes/tech.css`.
- Every `animation`, `animation-*`, `transition`, and `transition-*` declaration in `style.css`, and every hover `transform`, lives inside `@media (prefers-reduced-motion: no-preference)`. With reduced motion, the page is fully still and fully visible.
- Animate only `transform`, `opacity`, `box-shadow`, and `background-position`.
- Load and scroll-in animations use `animation-fill-mode: backwards`, never `both` or `forwards`. A filled end state would override the hover `transform` after the animation ends.
- The hero sequence finishes within 0.8 s. Only the dot drift and the green light loop.
- Hero timings, from the approved mockup:
  - The box drop takes 0.35 s with `cubic-bezier(.2,.9,.3,1.2)`, from `translate(8px,8px)` and a `0 0 0` shadow to its normal shadow.
  - `h1` rises at 0.15 s and `.pitch` at 0.25 s, each 0.3 s long, from `translateY(12px)` and opacity 0.
  - Contact buttons pop at 0.38, 0.44, 0.50, and 0.56 s, each 0.32 s long, from `scale(.6) translateY(8px)`, overshooting to `scale(1.08)` at 70%.
  - The photo pops at 0.3 s and takes 0.4 s.
  - The "Featured project" `h2` and `.feature` rise at 0.62 s.
- Hover, from the mockup:
  - `.btn` moves to `translate(-2px,-2px)` with a `6px 6px 0 var(--deep)` shadow.
  - The existing `.btn:active` press stays.
  - `.card` keeps its current lift.
  - `.feature` moves to `translate(-3px,-3px) rotate(-.6deg)` with a `8px 8px 0 var(--main)` shadow.
  - `.hero .photo` moves to `rotate(2deg) scale(1.02)`.
  - Transitions take 0.12 to 0.2 s.
- Always-on motion:
  - `.feature` dot pattern: `background-position` goes from `0 0, 0 0` to `14px 14px, 0 0` in 3 s, linear, looping forever.
  - `.status-dot`: 10 px green circle (`var(--ok)`) with a ring that pulses from `0 0 0 0` to `0 0 0 10px` and fades from `--ok` at 60% to transparent (use `color-mix`) in 1.6 s, looping forever.
- The status dot is `<span class="status-dot" aria-hidden="true"></span>`, placed first inside `.availability`. The availability text doesn't change.
- `js/motion.js` is loaded only by `index.html`, as `<script src="/js/motion.js" defer></script>`.
- `[data-reveal]` goes on `#about`, the `.box.label` div, and each `a.card` in `#projects`.
- Content is never hidden without JavaScript. CSS hides unrevealed items only under `html.motion-ready`. The script adds that class only when motion is allowed and `IntersectionObserver` exists.
- The repo is public. Commit no hostnames or personal details beyond what the site already shows.

## Review Focus

1. **Reduced motion.** A visitor with `prefers-reduced-motion: reduce` sees no running animations, and every `[data-reveal]` element shows at full opacity. Task 2's `motion_e2e.py` asserts this.
2. **Hover after load.** The hover lift on `.feature` and `.photo` must still work once the load animation has finished. This is the fill-mode trap. Task 2 hovers `.feature` after 1.2 s and asserts the computed `transform` isn't `none`.
3. **JavaScript off.** The cards and About box are visible. Task 2 runs a context with `java_script_enabled=False` and asserts opacity 1.
4. **Keyboard users.** Tabbing to a card that hasn't scrolled into view yet reveals it. Task 2 focuses the last card and asserts it has `in-view` within 600 ms.
5. **Phone width during the animation.** The box drop's `translate(8px,8px)` must not cause horizontal scroll at 375 px. Task 2 checks `scrollWidth <= innerWidth` 100 ms after load with motion on.

---

### Task 1: Motion styles, status light, and the motion check

**Files:**
- Modify: `themes/tech.css` (add `--ok`)
- Modify: `style.css`. Move the existing `.card` `transition` (about line 187) into the motion block. Append one `@media (prefers-reduced-motion: no-preference)` block with keyframes, load, hover, scroll-in, and always-on rules. Add a base `.status-dot` rule (size, shape, color, spacing) outside the block, because the dot itself isn't motion.
- Modify: `index.html` (status dot in `.availability`, `data-reveal` attributes)
- Test: `tests/check_site.py` (add `"ok"` to `TOKENS`, add `check_motion`, append it to `CHECKS`)

**Interfaces:**
- Produces:
  - Class `motion-ready` on `<html>`, which hides `[data-reveal]:not(.in-view)` with `opacity: 0` and `transform: translate(8px,8px)`.
  - Class `in-view`, which plays a 0.3 s rise or pop with `backwards` fill. Cards stagger 0.06 s by `nth-child`.
  - Task 2's script toggles both classes.
- Produces: `check_motion() -> list[str]` in `tests/check_site.py`. Task 2 extends it.

- [ ] **Step 1: Write the failing check.** Add `check_motion` and append it to `CHECKS`. It returns an error string for each of these:
  - `style.css` has an `animation` or `transition` property (regex `(?<![-\w])(animation|transition)(-[a-z-]+)?\s*:`) outside an `@media (prefers-reduced-motion: no-preference)` block. Find the blocks by brace matching after `_strip_comments`, cut them out, and scan the remainder.
  - `style.css` has a `:hover` rule that sets `transform` outside such a block.
  - No `@keyframes` exists in `style.css`.
  - `index.html`'s `.availability` lacks a `span.status-dot` with `aria-hidden="true"` as its first child element.
  - `#about`, `.box.label`, or any `a.card` in `#projects` lacks `data-reveal`.
  - `style.css` has `animation-fill-mode: both` or `forwards`, or an `animation` shorthand containing `both` or `forwards`.

  Also add `"ok"` to `TOKENS`.

- [ ] **Step 2: Run it and watch it fail.**
  - Run `python tests/check_site.py`.
  - Expected: `FAIL css: themes/tech.css missing token --ok`, and `FAIL motion` naming the `.card` transition and the `.card:hover` transform outside the block, no `@keyframes`, the missing status dot, and missing `data-reveal`. Every other check prints PASS.

- [ ] **Step 3: Implement.** Add the token, the markup, and the CSS, using the exact values in Global Constraints. Load selectors:
  - `.hero` (box drop)
  - `.hero h1`
  - `.hero .pitch`
  - `.contact-strip li:nth-child(1..4)`
  - `.hero .photo`
  - `.hero h2` and `.hero .feature`

  `.feature` carries two animations: `m-rise ... backwards, m-drift 3s linear infinite`.

- [ ] **Step 4: Run the checks.**
  - Run `python tests/check_site.py`. Expected: every line, including `PASS motion` and `PASS css`.
  - Run `node --test tests/*.test.mjs`. Expected: `# pass 29`, `# fail 0`.

- [ ] **Step 5: Commit.**

```bash
git add themes/tech.css style.css index.html tests/check_site.py
git commit -m "feat: snap-in, hover, and status-light motion on the home page"
```

### Task 2: Scroll-in script and browser tests

**Files:**
- Create: `js/motion.js`
- Modify: `index.html` (one `<script src="/js/motion.js" defer></script>` before `</body>`)
- Modify: `tests/check_site.py` (extend `check_motion`)
- Create: `tests/motion_e2e.py`
- Modify: `tests/screenshots.py`. Pass `reduced_motion="reduce"` when it creates each page. Full-page captures don't scroll, so the cards below the fold would otherwise never reveal. Reduced motion gives a still, fully visible page. This is the plan's ruling in place of the spec's "wait for animations to finish."

**Interfaces:**
- Consumes: `motion-ready`, `in-view`, and `[data-reveal]` from Task 1.
- Produces: `js/motion.js`, a plain script with no exports. When `matchMedia('(prefers-reduced-motion: reduce)')` matches or `IntersectionObserver` is missing, it does nothing. Otherwise it adds `motion-ready` to `document.documentElement` and observes every `[data-reveal]` (threshold 0.15). On the first intersection it adds `in-view` and unobserves the element.

- [ ] **Step 1: Write the failing tests.**

  Extend `check_motion` to return an error when any of these is true:
  - `js/motion.js` is missing.
  - `index.html` lacks a `<script>` with `src="/js/motion.js"` and a `defer` attribute.
  - Any other page from `pages()` references `motion.js`.

  Write `tests/motion_e2e.py` (usage: `python tests/motion_e2e.py http://localhost:8000`). Model it on `tests/demo_e2e.py`: collect console errors and page errors, and fail on any. It runs these cases:
  1. **Reduced motion** (`new_page(reduced_motion="reduce")`, 1280 × 900, `/`). Assert both of these:
     - `document.getAnimations().filter(a => a.playState === 'running').length === 0`.
     - Every `[data-reveal]` has computed opacity `"1"`.
     - `html` lacks `motion-ready`.
  2. **JavaScript off** (`browser.new_context(java_script_enabled=False)`). Every `[data-reveal]` has computed opacity `"1"`.
  3. **Motion on, load** (1280 × 900). Assert both of these:
     - After 1000 ms, no finite animation (`a.effect.getComputedTiming().iterations !== Infinity`) is still running.
     - Exactly two infinite animations are running: the `.feature` drift and the `.status-dot` pulse.
  4. **Hover after load.** After 1200 ms, hover `.feature`, wait 300 ms, and assert its computed `transform` isn't `"none"`. Do the same for `.hero .photo`.
  5. **Scroll-in.** With an 800 px tall viewport, at least one `a.card` starts without `in-view`. After `scrollIntoViewIfNeeded` on the last card and a 600 ms wait, every `a.card` has `in-view` and opacity `"1"`.
  6. **Keyboard.** On a fresh load, call `.focus()` on the last `a.card` and wait 600 ms. Assert it has `in-view`.
  7. **Phone width during the animation** (375 × 800). 100 ms after load, assert `scrollWidth <= innerWidth`.

  Print `ok   NAME` or `FAIL NAME: detail` for each case. Exit 1 on any failure. Print `all assertions passed` on success.

- [ ] **Step 2: Run the tests and watch them fail.**
  - Run `python tests/check_site.py`. Expected: `FAIL motion` reporting a missing `js/motion.js` and a missing script tag.
  - In one shell, run `python -m http.server 8000`. In another, run `~/workspaces/career/.venv/Scripts/python tests/motion_e2e.py http://localhost:8000`.
  - Expected: case 5 fails, because no card ever gains `in-view`. Case 6 fails the same way.

- [ ] **Step 3: Implement.** Write `js/motion.js` to the Interfaces contract, add the script tag, and make the `screenshots.py` change.

- [ ] **Step 4: Run everything.**
  - `python tests/check_site.py`: all PASS.
  - `node --test tests/*.test.mjs`: 29 pass.
  - `motion_e2e.py`: `all assertions passed`.
  - `screenshots.py http://localhost:8000`: `all assertions passed`, including the home-1280 Tab test.
  - `demo_e2e.py http://localhost:8000`: passes.

  Stop the local server you started.

- [ ] **Step 5: Commit.**

```bash
git add js/motion.js index.html tests/check_site.py tests/motion_e2e.py tests/screenshots.py
git commit -m "feat: reveal home sections on scroll, with browser motion tests"
```

- [ ] **Step 6: Review gate (controller, not the implementer).** Matthew views the home page with motion on, locally, before any push. Pushing `main` publishes the site and needs his go-ahead.
