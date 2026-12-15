# Site themes: design

Full design. Matthew chose the look from a working mockup on December 15,
2026, and chose the build approach (one file per theme) the same day.

## Intent

Matthew wants visitors to be able to restyle the whole site. The point is
personality and fun on top of a professional portfolio, plus a real dark mode.
It also shows recruiters a clean, tested theming system.

## What visitors see

- **The theme dot:** a small two-color dot at the right end of the floating
  nav pill, on every themed page. Its two halves show the current theme's main
  and accent colors.
- **The menu:** clicking the dot drops down a menu headed **Themes**. Each row
  has a color bubble (the theme's two colors) and the theme's name written in
  that theme's heading font. The current theme is marked.
- **Picking a theme:** the colors, the heading font, the body font, and the
  background pattern change at once, and the menu closes.
- **The choice sticks:** it applies on every page and on later visits.

| Name | Matthew's idea | Heading font | Body font | Colors and pattern |
|---|---|---|---|---|
| **Circuit** | Tech (today's look) | Lexend | Lexend | Unchanged: blue `#2f6bff`, gold `#ffb020`, dot grid. |
| **Midnight** | Dark mode | Space Grotesk | Space Grotesk | Navy black `#0e131d`, soft blue `#5b8cff`, gold. |
| **Snowfall** | Holiday (winter) | Fredoka | Nunito | Cranberry `#c8102e`, evergreen `#1f7a4d`, snow dots. |
| **Webslinger** | comic-book superhero | Bangers | Nunito | Red `#d62828`, navy `#0b2a6f`, blue `#1d4ed8`, web lines. |
| **Victory Lap** | cartoon race car | Racing Sans One | Nunito | Race red `#e10600`, yellow `#ffcc00`, hazard stripes. |
| **Tide Pool** | Coastal | Pacifico | Nunito | Teal `#1f7a8c`, coral `#f4a261`, sand `#f6efe2`, waves. |

Every value in this table is a first draft from the mockup
(`.superpowers/brainstorm/1786-1797361991/content/theme-picker-v2.html`). The
builder may adjust shades to meet the contrast rule (see Constraints), and must
keep each theme's character.

## Goals

- Six themes, switchable from any themed page, remembered across pages and
  visits.
- The default theme for a first-time visitor:
  - Midnight, if their device prefers dark mode (`prefers-color-scheme: dark`).
  - Circuit otherwise.
  - Once a visitor picks a theme, their pick always wins.
- No flash of the wrong theme while a page loads.
- Every theme passes the site's readability (contrast) rules.
- Adding a seventh theme later means adding one file and one menu entry.

## Non-goals

- No seasonal auto-switching. Snowfall is a regular theme, available all year.
- The wedding RSVP demo pages under `projects/wedding-rsvp/demo/` keep their
  own look. Themes don't apply there.
- The link-preview image (`img/og-card.png`) stays in Circuit.
- No theme-specific layouts. Themes change only colors, fonts, and patterns.

## Anti-goals

- **Trademark problems:**
  - No franchise character names, logos, catchphrases, or artwork.
    Webslinger and Victory Lap only borrow colors and a general feel.
  - "Webslinger" is a common nickname that Matthew chose. Keep it as written.
- **Unreadable text:** no theme may fail the 4.5:1 contrast rule on any text
  pairing the site uses.
- **A broken site when the script fails:** without JavaScript, or if a theme
  file fails to load, the page shows Circuit and works normally. The dot
  doesn't need to work without JavaScript.
- **A slower first load for everyone:**
  - A visitor downloads only the theme file and fonts they're using.
  - The other themes' fonts load only when the menu opens, so the names show in
    their fonts.
- **Inaccessible menu:**
  - The dot is a real button with an accessible name (`Themes`) and
    `aria-expanded`.
  - The menu works with the keyboard: Enter or Space opens it, the arrow keys
    move between themes, Enter picks, and Escape closes and returns focus to the
    dot.
  - Each theme row is announced with its name and whether it's selected.
- **Motion for people who turned it off:** the menu's drop animation sits in the
  existing `prefers-reduced-motion: no-preference` block, as `check_motion`
  enforces.

## Constraints

- **Static site:** plain HTML, CSS, and vanilla JavaScript, deployed on Vercel.
  No build step and no framework.
- **Pages:** eight pages carry `<html data-theme="tech">` and link
  `/style.css` and `/themes/tech.css`. `check_theme_attr` enforces this. The
  eight are the home page, six case studies, and `img/og-card.html`.
- **Token rule:** all colors in `style.css` come from theme tokens
  (`check_css`). The case study diagrams use tokens too, so they re-color
  automatically.
- **Contrast rule:** `check_contrast` checks text pairings at 4.5:1. Today it
  reads only `themes/tech.css`.
- **Token roles:** `--deep` does several jobs today: heading text, button text
  and borders, focus outline, hard shadows, the label pill background, and
  diagram strokes. In a dark theme, these roles need different colors. Button
  text on the gold `--accent`, for example, must stay dark while headings turn
  light.
- **Public repo:** no hostnames or personal details in committed files.
- **Publishing:** pushing `main` publishes the site and needs Matthew's
  go-ahead each time.

## Approaches considered

1. **One file per theme, loaded on demand (chosen).**
   - Each theme is a file in `themes/`.
   - A tiny inline script at the top of each page applies the saved theme
     before the first paint.
   - A small picker script builds the dot and the menu.
   - Visitors download only what they use.
2. **Every theme in one stylesheet.**
   - Switching is instant.
   - Every visitor downloads all the themes, and the file grows with each new
     theme.
3. **No script.** A CSS-only menu can't remember a choice across pages, so it
   resets on every link click.

## Decided by Matthew

- The six themes, their names (including "Webslinger"), and the mockup's look
  and fonts.
- The theme dot opens a dropdown titled **Themes**, with a color bubble and the
  name in a matching font for each theme.
- Approach 1.

## Builder's calls (Claude's proposals; Matthew can correct them)

- **Theme files:**
  - `themes/tech.css` stays Circuit, so nothing that links it breaks.
  - New files: `themes/midnight.css`, `themes/snowfall.css`,
    `themes/webslinger.css`, `themes/victory-lap.css`, and
    `themes/tide-pool.css`.
  - Each file defines the same token set under its own
    `[data-theme="<id>"]` selector, with ids `midnight`, `snowfall`,
    `webslinger`, `victory-lap`, and `tide-pool`. Circuit keeps the id `tech`.
- **Token split:** add tokens where a role must differ between light and dark
  themes:
  - `--font-display` for headings.
  - `--on-accent` for text on `--accent`.
  - `--shadow-ink` for hard shadows.
  - Point `style.css` at the right token for each role.
- **Contrast checks:**
  - `check_contrast` covers every theme file.
  - It adds the `on-accent`/`accent` pairing and any new text pairing the token
    split creates.
- **Head script (inline, about 10 lines, identical on every themed page):**
  1. It reads the saved theme from `localStorage`. With nothing saved, it uses
     the dark-mode preference.
  2. It sets `data-theme` on `<html>`, before first paint.
  3. If that theme isn't `tech`, it adds that theme's `<link rel="stylesheet">`.
  4. If `localStorage` throws, as in some private modes, it falls back to
     Circuit.
- **Picker script:** `js/themes.js`, deferred, on every themed page except
  `img/og-card.html`.
  - It builds the dot inside `.nav`, and builds the menu.
  - It holds the theme list: id, name, two bubble colors, and font.
  - On open, it loads the menu-name fonts with one Google Fonts request.
  - On pick, it swaps the theme link, sets `data-theme`, and saves the choice.
- **Fonts:**
  - Each theme file loads its own fonts with `@import` from Google Fonts, the
    way `tech.css` does today.
  - Nunito is shared by four themes.
- **Patterns:** each theme supplies `--pattern-dots` (used by the featured
  project card) in its own style: snow dots, web lines, hazard stripes, or
  waves.
- **Motion pieces:** `--ok` (the "open to work" light) and the About panel
  tiles use tokens, so they follow the theme with no extra work.
- **Tests:**
  - `check_site.py` asserts the following:
    - Every theme file exists and defines the full token set.
    - Every theme passes contrast.
    - The head script is identical on every themed page.
    - `js/themes.js` is loaded on every themed page except the card page.
    - The demo pages don't load it.
  - A Playwright test (`tests/themes_e2e.py`) covers the following:
    - It opens the menu by mouse and by keyboard.
    - It picks each theme and asserts that `data-theme` and one token value
      change.
    - It reloads and navigates to a case study to confirm the choice persists.
    - It checks the dark-preference default.
    - It checks that the page still works and shows Circuit with JavaScript
      off.
    - It checks that no horizontal scroll appears at 375 px with the menu open.
  - `tests/screenshots.py` adds a run per theme on the home page at 1280 px.

## Settled after the builder check (Claude's calls)

- **Link-preview card page:** `img/og-card.html` keeps its static
  `data-theme="tech"` and its `tech.css` link. It gets neither the head script
  nor `js/themes.js`, so `tests/render_og.py` always renders Circuit. The
  "identical head script" test covers the seven visitor-facing pages.
- **Fallback when a theme file fails:**
  - `themes/tech.css` matches `:root, [data-theme="tech"]`, so its tokens are
    the default for every page.
  - Other theme files override with `[data-theme="<id>"]`, which has higher
    specificity. If a theme file fails to load, the page falls back to Circuit
    for that view, and the visitor's choice isn't changed.
  - `check_site.py`'s token-block parsing is updated to accept that selector.
- **The `tech.css` link stays on every page,** as the base and fallback. A
  non-Circuit visitor still downloads `tech.css` (a few hundred bytes and the
  Lexend `@import` stylesheet). Font files download only when a font is used.
  The head script and the picker add or swap a second `<link>` for the chosen
  theme. They never remove `tech.css`.
- **Token mapping per theme:** use the full token sets from the mockup
  (`theme-picker-v2.html`, the `.stage[data-t=…]` rules) as the starting values
  for each theme's `--bg`, `--surface`, `--ink`, `--deep`, `--main`,
  `--main-text`, `--accent`, and `--soft`.
  - In Webslinger, red is `--main`, navy is `--deep`, and blue is `--accent`.
  - In Victory Lap, red is `--main` and yellow is `--accent`.
  - In Tide Pool, teal is `--main`, coral is `--accent`, and sand is `--bg`.
  - The dot's two halves and each menu bubble show `--main` and `--accent`.
- **Token split:**
  - The builder finds every place in `style.css` where one token does two jobs
    that must differ in a dark theme, and may add tokens beyond the three named.
    Examples are the label pill, `.window-title`, `.pill`, the diagram strokes,
    and the focus outline.
  - Every token is defined in every theme file, including `tech.css`. Circuit's
    values must render exactly as the site does today.
  - In Midnight, hard shadows use a color that's visible on the dark
    background, such as the theme's `--main`, so the chunky look survives.
- **Contrast coverage:** the builder audits `style.css` for every text color
  set against a background color the site actually uses. `check_contrast`
  tests each of those pairings in every theme, at 4.5:1.

## Left to the builder

- Exact shades within each theme's palette, as needed to pass contrast.
- Menu sizing, spacing, and the drop animation, within the site's chunky style
  (thick borders, hard offset shadows).
- Where the dot sits in the nav on phones, as long as it fits at 375 px with no
  horizontal scroll.
