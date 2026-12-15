# About side panels: design

Short design (small change). Matthew picked option C from mockups on
December 15, 2026.

## Intent

The two side panels next to the About text show only a circuit-trace pattern,
which reads as empty boxes. Matthew wants them to present content with icons
instead of words, and to animate in the same spirit as the home page motion.

## Goals

- **Left panel, "about you":** three icons on a circuit trace.
  - Map pin: "Mesa, Arizona".
  - Graduation cap: "B.S. and M.S. in Computer Science, Arizona State
    University".
  - Briefcase: "Open to work, January 2027".
- **Right panel, "your stack":** four technology icons on a circuit trace.
  - C# and .NET.
  - TypeScript and React.
  - Python.
  - SQL and PostgreSQL.
- **Animation:**
  - A gold (`--accent`) pulse runs along each panel's trace, top to bottom, in
    a 3.6 s loop. The two panels run half a cycle apart.
  - Each icon's tile flashes `--accent` as the pulse reaches it.
- **Hover:**
  - An icon's tile lifts 2 px.
  - A label pill with the text listed in the preceding sections appears above it.

## Non-goals

- Panels stay hidden on phones (under 720 px), as they are today.
- No links from the icons.
- No new facts. Every label repeats something already on the site (hero, About
  text, case studies, or résumé).

## Anti-goals

- **Motion for people who turned it off:** with reduced motion, no pulse and no
  flashing, only still icons on the trace. All animation and the hover lift live
  inside `@media (prefers-reduced-motion: no-preference)`, as `check_motion`
  already enforces.
- **Colors outside the theme:** icons and traces use theme tokens only, no
  brand colors.
- **Heavy page:** no icon font or icon library at runtime.

## Approaches considered

- **A: tech stack only.** Shows only the stack, so the panels lose the "about
  you" facts.
- **B: line icons for kinds of work.** Abstract. It doesn't say what Matthew
  actually uses.
- **C: about you, then your stack.** Chosen. The mockup is
  `.superpowers/brainstorm/1786-1797361991/content/side-panels.html`
  (gitignored).

## Builder's calls (Claude's proposals)

- **Markup:**
  - Static inline SVG in `index.html`, one per panel. There's no JavaScript;
    the label pill is CSS-only, shown on `:hover` of the icon group.
  - Each icon keeps a `<title>` for the native tooltip.
- **Technology icons:**
  - Use the real logos as monochrome paths in `--deep`, where a CC0 icon set
    (Simple Icons) has them.
  - Where a logo isn't available, use the mockup's short text badge, such as
    "C#". The builder records which.
  - Brand colors aren't used, so the panels stay in the theme.
- **Accessibility:**
  - The panels stay `aria-hidden="true"`, because every label repeats content
    that's already in the hero and the About text.
  - The panels have no keyboard focus stops.
- **Layout:**
  - The SVG uses `preserveAspectRatio="xMidYMid meet"` over the existing
    `--pattern-circuit` background, so no icon is cropped at any panel height.
- **Tests:**
  - `check_home` asserts each `.side` holds one `svg` with the expected number
    of icon groups (three and four), each with a non-empty `<title>`.
  - `tests/motion_e2e.py` case 3 currently expects exactly two infinite
    animations. It's updated to also allow the two trace pulses and the seven
    tile flashes. A new case asserts that the pulses don't run with reduced
    motion.
