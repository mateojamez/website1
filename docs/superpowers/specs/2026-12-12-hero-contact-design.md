# Hero pitch, contact strip, and link previews

Date: December 12, 2026. Size: small change. Backlog items 1, 2, and 5 from
`docs/superpowers/ideas/2026-11-25-portfolio-improvements.md`.

## Intent

Matthew finishes his M.S. and his ConnexPay internship in December 2026 and is
job hunting. The home page's first screen should tell a recruiter what he does,
that he's available, and how to reach him, and links to the site should show a
preview card when shared.

## Goals

- A pitch line under the name, from Matthew (December 12, 2026): software
  developer or engineer roles, anything in software, Greater Phoenix area or
  remote, not relocating, can start January 2027. Education from `master.md`.
  Draft:
  - "Software developer · M.S. in Computer Science, Arizona State University,
    December 2026"
  - "Open to software developer and engineer roles in the Phoenix area or
    remote, starting January 2027."
- A row of four buttons directly under the pitch, above the featured project:
  **Résumé** (`/resume.pdf`), **LinkedIn**
  (`https://www.linkedin.com/in/matthew-rajewski-9422a3261/`), **GitHub**
  (`https://github.com/mateojamez/`), **Email** (`mailto:` the address already
  on the page).
- Link previews on the home page and the six case studies: `og:title`,
  `og:description`, `og:image`, `og:url`, `og:type`, `twitter:card`, and a
  canonical URL. A favicon on every portfolio page.

## Non-goals

- No layout change beyond the hero (approach 1 below). The featured project
  stays in the hero.
- No nav bar change. No `Person` JSON-LD (can come later).
- Demo pages under `projects/*/demo/` get no previews; they're `noindex`.

## Anti-goals

- Matthew's phone number on the site. The banned list blocks it in page text,
  but `check_site.py` doesn't read PDFs, so the résumé PDF is checked by hand
  and must not contain it, unless Matthew says otherwise.
- Claims not in `master.md` or Matthew's own words.

## Approaches

1. **Add to the current hero.** Pitch under the name, buttons under the pitch,
   featured project below. Smallest change; contacts and real work both in the
   first screen. **Chosen by Matthew.**
2. Hero as a pure introduction, featured project moved to its own section.
   Cleaner first screen, bigger change, work one scroll later.
3. Contacts in the nav bar. Smaller and easier to miss; only useful on top of 1.

## Builder's calls

- Buttons use the existing `.btn` style and wrap on narrow screens. External
  links open in the same tab.
- The `og:image` is a 1200 × 630 PNG card in theme colors with the name and
  pitch, rendered once from a small HTML file with Playwright and committed.
  The favicon is an SVG monogram in theme colors.
- `check_site.py` gains checks for the pitch, the four buttons, `resume.pdf`
  existing, and the preview tags on each portfolio page.
