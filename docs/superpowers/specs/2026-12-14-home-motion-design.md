# Home page motion: design

Short design (small change). Approved approach chosen with mockups on
December 14, 2026.

## Intent

Matthew wants the site to feel animated and alive instead of static,
specifically in the first second after the page loads and on hover. Motion
should match the site's chunky look (thick borders, hard offset shadows):
snappy and physical, not slow or floaty.

## Goals

- **Load (home page):** the hero "snaps in" in about 0.7 s. The box drops onto
  its shadow. The name and pitch rise. The four contact buttons pop in one after
  another. The photo pops, and the featured project rises.
- **Scroll-in (home page):** the About box and each project card snap in the
  same way the first time they scroll into view.
- **Hover (site-wide):**
  - Buttons (`.btn`) lift off their shadow on hover and press in on click.
  - Cards (`.card`) lift.
  - The featured project (`.feature`) lifts and tilts slightly.
  - The hero photo rotates slightly and grows.
- **Always-on, small:**
  - The dot pattern on the featured project drifts slowly.
  - A green "open to work" light pulses before the availability line.

## Non-goals

- Case study pages don't get load or scroll-in animations. They only get the
  site-wide hover rules.
- No floating photo, magnetic buttons, mouse-tilt box, typing effect, or circuit
  trace drawing. Matthew turned these off in the mockups.
- No animation library.

## Anti-goals

- **Motion for people who turned it off:** visitors with `prefers-reduced-motion:
  reduce` must see a fully still page. Every animation and transition lives
  inside `@media (prefers-reduced-motion: no-preference)`.
- **Hidden content:** content must never stay hidden if JavaScript fails or is
  off. Only hide-before-reveal when a script has marked the page as ready.
- **Layout shift:** animate only `transform`, `opacity`, `box-shadow`, and
  `background-position`, never size or position properties.
- **Slow first impression:** the whole hero sequence finishes within about
  0.8 s. Nothing loops except the dot drift and the green light.

## Approaches considered

- **Motion style.** Matthew picked A (Snap in) and two pieces of C (drifting dots
  and the pulsing light).
  - A: Snap in. Pop into place, then stay still, with physical hover.
  - B: Boot up. A terminal-style typed name and traces drawing in. Rejected.
  - C: Always alive. Constant drift, float, pulse, magnetic buttons, and tilt.
    Only two pieces kept.
- **Scope.** Matthew picked option 2: the hero, the rest of the home page, and
  hover rules site-wide.
  - Option 1, the hero only, leaves the rest of the page still.
  - Option 3, the whole site, risks busy case studies and more test work.

The mockup is in `.superpowers/brainstorm/` (gitignored): `motion-directions.html`
and `a-plus-c.html`.

## Builder's calls (Claude's proposals)

- **Load sequence:** pure CSS keyframes. Timings and easing match the mockup:
  - The box drop takes 0.35 s with a `cubic-bezier(.2,.9,.3,1.2)` overshoot.
  - Buttons start 0.38 s in, 0.06 s apart.
  - The animation plays on every visit, because it is short.
- **Scroll-in:** one small script, `js/motion.js`, loaded with `defer` on the
  home page only.
  - It adds `motion-ready` to `<html>`. CSS hides not-yet-revealed items only
    under `.motion-ready`.
  - An `IntersectionObserver` adds `in-view` once per item.
  - With no `IntersectionObserver` support, it reveals everything at once.
- **Green light:**
  - A decorative `<span class="status-dot" aria-hidden="true">` before the
    availability text.
  - Its color is a new theme token, `--ok: #22c55e`, in `themes/tech.css`. That
    keeps the rule that all colors come from tokens.
  - It doesn't count as text, so the 4.5:1 contrast rule doesn't apply. The
    availability text stays as it is.
- **Hover:** extends the existing `.btn`, `.card`, and `.feature` rules in
  `style.css`. These rules already apply on every page, so case studies inherit
  them.
- **Tests:**
  - `tests/check_site.py` gains a check that every `animation` or `transition`
    declaration in `style.css` sits inside a `prefers-reduced-motion:
    no-preference` block, and that `js/motion.js` exists and is loaded only on
    the home page.
  - `tests/screenshots.py` waits for animations to finish before it captures, so
    screenshots aren't taken mid-animation.
  - A Playwright check loads the home page with reduced motion emulated and
    checks that no element has a running animation and that everything is
    visible.
