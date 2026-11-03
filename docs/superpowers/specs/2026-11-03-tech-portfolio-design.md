# Tech portfolio redesign — design

Date: November 3, 2026
Repo: `website1` (GitHub `mateojamez/website1`, served by Vercel at `mateojamez.com`)

## Intent

Turn `website1` from an unfinished placeholder page into Matthew Rajewski's
developer portfolio. The one thing a recruiter or hiring manager should take
away in 30 seconds: **Matthew builds real projects end to end.**

That drives every choice: fewer, deeper projects; each one shown from problem
to shipped system; one honest "hard part" per project.

The site will eventually offer several fun visual themes (for example
superhero-, block-game-, and creature-collector-inspired). **This round builds
only the tech theme**, but the styling must be structured so later themes are
a drop-in addition, not a rewrite.

## Goals

- A home page that keeps the current `website1` layout (see Layout) and shows
  six projects: one featured hero plus a grid.
- One case study page per project, from a shared template.
- A tech theme: "Soft Circuit" structure in the Slate & Electric palette with
  the Lexend font (chosen by Matthew from mockups).
- Theme-ready CSS: every color, font, radius, border width, shadow, and
  background pattern comes from CSS custom properties grouped under a theme
  selector.
- Works on phones (no horizontal scroll, readable at 375 px wide) and desktop.

## Non-goals (this round)

- The other themes and the theme picker UI. Only the structure that makes them
  easy.
- A blog, CMS, contact form, analytics, or any backend.
- Changing `computeit/` or `geogebra/`. They stay exactly as they are and keep
  working at their current URLs.
- DNS or Vercel project configuration changes.

## Anti-goals (would make this a failure even if it works)

- **Any claim not backed by a source.** Allowed sources are Matthew's master
  career record (`~/workspaces/career/master.md`) and the project's own repo
  folder (code, README, docs, commit history). No invented metrics, skills, or
  results. Items marked `(unverified)` in `master.md` do not appear unless the
  repo itself shows them.
- **Publicizing the excluded ConnexPay item (see `master.md`).** It does not
  appear anywhere on the site: not as a card, a hard part, or a bullet.
- **Identifying the wedding couple or exposing their site.** No couple names
  (first, last, or nicknames), no link to the live wedding site, no link
  to its GitHub repo, no screenshots, no hosted database details, no mention of the
  dashboard path. The project is titled "Wedding RSVP Platform".
- **Exposing the home lab.** No IP addresses, hostnames, subdomains, ports,
  which services are internet-facing, MAC addresses, backup locations, or key
  material. Describe the architecture generically ("self-hosted VPN
  coordination server", "reverse proxy with internal TLS").
- **Publishing employer-owned material.** No ConnexPay or MTS Painting code,
  screenshots, or internal names beyond what `master.md` already states.
- **Overclaiming team work.** ReceiptShield is a team capstone; the page must
  say so and describe Matthew's part.
- Anything that reads as a specific game or brand (in this theme or later
  ones): no logos, characters, names, or recognizable art.
- Phone number on the site.

## Constraints

- **Stack:** plain HTML and CSS, as `website1` is today. No framework, no
  build step, no package manager. A small amount of vanilla JS is fine (theme
  hook, nav toggle on mobile). Vercel serves the repo as static files.
- **Deploys are public.** Pushing `main` publishes to `mateojamez.com`. Work on
  a branch; do not push or merge without Matthew's go-ahead.
- **Content sources (Matthew, November 3, 2026: "feel free to develop case
  studies from the repo's folders"):** case studies draw from `master.md` and
  each project's folder. The folder paths are in
  `docs/superpowers/sources.local.md`, which git ignores because the wedding
  folder names contain the couple's names. ConnexPay and MTS Painting have no
  repo, so they draw from `master.md` only.
- **Team attribution from evidence:** for team repos (ReceiptShield), describe
  Matthew's part using `master.md` and commits he authored. Do not credit him
  with teammates' work.
- **Matthew reviews every case study's text before it's published.**
- Repo hygiene: add `.superpowers/` to `.gitignore`.

## Decided by Matthew

### Projects (home page order)

| Slot | Project | Notes |
|---|---|---|
| Hero ("latest project") | ReceiptShield | Team-built; Matthew's part from `master.md` (Endless Moments entry). |
| Grid 1 | Home lab | Raspberry Pi Zero 2 W running a self-hosted mesh VPN coordinator, password manager, DNS ad-blocking, reverse proxy, CalDAV sync, print server, and a custom dashboard with small Python APIs; encrypted, restore-tested daily backups; the outage diagnosis and recovery. |
| Grid 2 | Wedding RSVP Platform | Production static site with a hosted-database RSVP flow by household and a private response dashboard. Folds in the earlier wedding site as its predecessor. No names, links, or screenshots. |
| Grid 3 | ConnexPay internship | Experience card: .NET 9 payments backend and React portal. No code or screenshots. Hard part is the payment search API consolidation and paired frontend release, never the excluded ConnexPay item (see `master.md`). |
| Grid 4 | MusicMatcher | ASP.NET REST and SOAP services, Spotify and YouTube OAuth, role-based access. |
| Grid 5 | MTS Painting automation | Power Automate desktop flows, SharePoint, Microsoft 365. |

Explicitly excluded: Modpack Updater. Also left off: CSE 578, CSE 475, CSE 469
blockchain, MathAlarm, Mapi.

### Layout (kept from current `website1`)

1. Floating pill nav at the top: Home · Projects · About.
2. Hero box: left side "latest project" feature card, right side Matthew's
   photo (`mateo.jpg`).
3. About band: three parts — narrow decorative panel, centered About text,
   narrow decorative panel.
4. A small "Featured Projects" label box.
5. Project grid box (the five grid projects).

Every section sits in a thick-bordered, rounded box with a hard offset shadow,
as in the Soft Circuit mockup.

### Tech theme tokens

- Background `#eef1f5` (cool gray)
- Ink / shadows `#151a21` (near-black)
- Structure / borders `#2f6bff` (electric blue)
- Accent / buttons / tags `#ffb020` (amber)
- Card fills `#dfe8ff` (light blue) and `#ffeccc` (light amber), alternating
- Font: Lexend (Google Fonts), heavy weights for headings
- Accents: subtle dot-grid fill inside feature cards, circuit-trace pattern on
  the About side panels. Abstract only.

Reference mockup: `.superpowers/brainstorm/*/content/soft-circuit-palettes.html`
(option 4).

### Case study template

Each project page has, in order:

1. Header: name, one-line summary, Matthew's role (and team size if a team),
   dates, stack tags.
2. The problem: two or three sentences, who needed it and why.
3. What I built: the parts end to end, with a simple architecture diagram
   (inline SVG in theme colors).
4. The hard part: one real problem and how it was solved.
5. Results: concrete outcomes from `master.md` only.
6. Links: live site or code where safe and owned by Matthew; "Back to
   projects" button.

ConnexPay and MTS Painting use the same template without code links.

- **No screenshots this round** (Claude's call). The inline SVG diagram is the
  only visual on a case study. Screenshots can be added later after a
  redaction pass.
- **Thin sections are dropped, not padded** (Claude's call). If no source
  supports a section, such as Results for MTS Painting, leave it out.
- **Links:** only to repos Matthew owns and that are safe to show. The
  wedding repo and site are never linked; ReceiptShield's repo belongs to a
  teammate, so no code link there.

## Claude's calls (Matthew can override)

- **Theme mechanism:** `data-theme="tech"` on `<html>`; all tokens defined in
  `themes/tech.css` under `[data-theme="tech"]`. Layout CSS (`style.css`)
  references only tokens, never raw colors. A later theme is a new
  `themes/<name>.css` plus a picker that sets the attribute and remembers it in
  `localStorage` (guarded with try/catch).
- **URLs:** `/projects/<slug>/index.html` for case studies (for example
  `/projects/receiptshield/`). Slugs: `receiptshield`, `homelab`,
  `wedding-rsvp`, `connexpay`, `musicmatcher`, `mts-automation`.
- **Nav targets:** Home → `/`, Projects → `/#projects`, About → `/#about`.
  The old subdomain links (`projects.`, `about.`) are replaced; no separate
  About page this round.
- **Old Fredoka font files and the unused images** stay in the repo for now
  (later themes may use them); nothing new depends on them.
- **Grid with five cards:** a 3-column grid on desktop (3 + 2, second row
  centered), 2 columns on tablet, 1 on phone.
- **Accessibility:** semantic HTML, alt text, visible focus states, contrast
  of at least 4.5:1 for body text (amber is for fills behind dark text, never
  for text on light backgrounds).
- **Branching:** build on a `portfolio-tech-theme` branch.

## Left to the builder

- Exact spacing, type scale, breakpoints, and hover/press effects within the
  look above.
- Diagram drawing details for each case study.
- File organization beyond the paths named here.
- Image optimization (sizes and formats).
