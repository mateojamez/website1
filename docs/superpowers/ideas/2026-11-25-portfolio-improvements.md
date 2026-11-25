# Portfolio improvements backlog

Date: November 25, 2026

Ten improvements from a survey of developer portfolios. Sources: the most-starred
portfolio repos on GitHub (`emmabostian/developer-portfolios`,
`saadpasta/developerFolio`, `RyanFitzgerald/devportfolio`, `cobiwave/simplefolio`,
`magicuidesign/portfolio`, `itsnitinr/vscode-portfolio`), an HTML scan of 65
random sites from `emmabostian/developer-portfolios` plus nine well-known
engineers' sites, and hiring-manager advice articles. Scan percentages are lower
bounds: client-rendered sites hide features from a raw HTML scan.

| Feature | Random sample (65) | Known sites (9) | This site (Nov 25) |
|---|---|---|---|
| GitHub link | 67% | 9 | Yes |
| LinkedIn link | 67% | 5 | No |
| `og:image` link preview | 56% | 8 | No |
| Experience or timeline | 58% | 5 | No |
| Dark mode or theme switch | 49% | 6 | No |
| Résumé link | 41% | 2 | No |
| Live demo links | 13% | 0 | No |
| Skip link | 9% | 1 | No |
| `prefers-reduced-motion` | 7% | 2 | No |

## The list

1. **Contact strip in the hero.** Résumé (PDF), LinkedIn, GitHub, and Email
   buttons in the first screen.
2. **Hero as a pitch.** One line on focus plus availability ("M.S. in CS,
   December 2026 · open to full-stack roles"). Wording sourced from `master.md`.
3. **Code and demo links per case study.** Only where sharing is allowed (see
   constraints). Short screen recordings stand out: 13% link live demos.
4. **Dark mode as the first extra theme.** New token file under `[data-theme]`,
   toggle that defaults to `prefers-color-scheme` and persists in
   `localStorage`.
5. **Link previews and metadata.** `og:image`, `og:title`, `og:description`,
   favicon, canonical URL, `Person` JSON-LD.
6. **Experience and education timeline.** ConnexPay, MTS Painting, ASU (B.S.,
   M.S. in progress), each linking to its case study.
7. **Skills tied to evidence.** Grouped skills, each linking to the case study
   that uses it, instead of a logo wall.
8. **Case study layout upgrade.** At-a-glance panel (role, team, timeline,
   stack, links), table of contents, previous and next project links.
9. **"How this site is built" page.** Theme tokens, `tests/check_site.py`,
   screenshot tests, the Vercel function, repo link.
10. **Accessibility and performance as visible quality.** Skip link,
    reduced-motion handling, responsive WebP or AVIF hero photo (`mateo.jpg` is
    194 KB), self-hosted Lexend, Lighthouse 100s reported on item 9's page.

**Skip:** 3D or WebGL scenes, a command palette, a contact form.

## Outside the site: GitHub profile

- The two public wedding repos have descriptions that name the couples. Make them
  private or change the descriptions before more traffic goes to the profile.
- No bio, website link, or profile README. The `website1` repo's homepage points
  to an old `vercel.app` URL instead of `mateojamez.com`. Pin the showcase repos.

## Constraints learned

- **ReceiptShield code is owned by EndlessMoments LLC.** Don't link or publish
  its code, even though the repo is public. Showcase it without code.
