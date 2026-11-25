# Project windows — design

Date: November 25, 2026
Repo: `website1` (GitHub `mateojamez/website1`, served by Vercel at `mateojamez.com`)
Builds on: `2026-11-03-tech-portfolio-design.md` (its anti-goals and constraints still apply)

## Intent

Let an employer use a project, not only read about it. Each project can show a
**window**: a framed, working view of the product inside its case study. This
round builds the window component and the first window, an interactive copy of
the Wedding RSVP Platform's RSVP flow running on fictional data.

Why: case studies say what Matthew built; a window proves it. An employer can
look up a guest, fix a typo'd name, RSVP for a household, and watch the
couple's dashboard update, in under a minute, without anything real exposed.

## Goals

- A reusable **window** component in the tech theme ("theme window", chosen by
  Matthew from mockups): blue title bar with the window title and two
  decorative squares, a tab row, a thick `--main` border, `--shadow-lg`.
- The **wedding RSVP demo** at `/projects/wedding-rsvp/demo/`: the production
  RSVP code from the source repo with its database swapped for an
  in-browser fake holding fictional data.
- The wedding case study shows the demo in a window with two tabs, **Guest
  view** and **Couple's view**, plus **Open full screen** and **Reset demo**.
- The wedding case study text is rewritten to match the source repo's code as
  it is now.
- A **Live demo** badge on the wedding card on the home page.

## Non-goals (this round)

- The ReceiptShield window. Matthew is looking for a recording. No window and
  no "coming soon" placeholder until a recording exists. The component should
  not rule out a video window later, but don't build video support now.
- Windows for other projects.
- The rest of the wedding site (home, details, registry pages).
- Keeping the demo in sync with the source repo automatically. It's a snapshot.
- Any other backlog item in `docs/superpowers/ideas/2026-11-25-portfolio-improvements.md`.

## Anti-goals

Everything in the November 3 anti-goals, plus:

- **Anything real in the demo.** No real couple, guest, initials, address,
  venue, date, phone, or contact name. The source repo hard-codes some of these
  outside `wedding-config.js`: page `<title>`s, footer names, crest initials,
  and contact names inside error messages in `rsvp-app.js`. All must go.
- **Any connection to the real database.** No Supabase URL, project ref, key,
  or `supabase-js` import anywhere in `website1`. The demo makes no network
  requests other than its own static files and Google Fonts.
- **A demo that could pass for a real wedding site.** Every demo page carries a
  visible "Demo with fictional guests" note, and `<meta name="robots"
  content="noindex">`.
- **Naming or linking the source.** The source repo's name contains a couple's
  name. It appears only in gitignored local files
  (`docs/superpowers/sources.local.md`), never in committed files or on the
  site. Committed files call it "the source repo".

## Constraints

- Plain HTML, CSS, and small vanilla JS, no build step, served statically by
  Vercel (unchanged from November 3).
- Work on branch `project-windows`. Pushing or merging needs Matthew's
  go-ahead; merging publishes the site.
- Source snapshot: the source repo at commit `cae2b15`. Its path is in
  `docs/superpowers/sources.local.md` (gitignored).
- Matthew confirmed (November 25, 2026) that the source repo's art (decals and
  SVG ornaments) is OK to reuse. Photos of the couple are not used. `crest.svg`
  and the inline crest SVGs carry the couple's initials and must get fictional
  initials.

## Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| **A. Copy the real code, fake the database.** Copy the RSVP pages, JS, CSS, and art; replace the four database calls with an in-browser fake on fictional data; embed with an `iframe`. | The real shipped code with no backend, cost, or abuse risk. A snapshot that won't follow later source changes. | **Chosen** by Matthew. |
| B. Rebuild the flow in the portfolio's style. | Visually consistent, but no longer the shipped product. | Rejected. |
| C. A separate demo Supabase project with fictional data. | A real backend, but strangers write to a shared database that needs resets and abuse protection, and free-tier projects pause when idle. | Rejected. |

## Design

### Window component

Markup lives in the case study page; styles in `style.css`, using only theme
variables so future themes restyle it.

```
┌──────────────────────────────────────────────┐
│ Wedding RSVP · live demo               ▢ ▢   │  title bar, --main fill
├──────────────┬───────────────┬───────────────┤
│ Guest view   │ Couple's view │               │  tab row, --soft fill
├──────────────┴───────────────┴───────────────┤
│                 <iframe>                     │
└──────────────────────────────────────────────┘
   [ Open full screen ↗ ]   [ Reset demo ]        .btn
```

- Tabs are buttons with `role="tab"`, `aria-selected`, and arrow-key
  navigation. Switching a tab changes the `iframe` `src` between
  `demo/rsvp.html` and `demo/dashboard/`.
- **Open full screen** links to whichever view is showing, in a new tab.
- **Reset demo** clears the demo's `localStorage` key and reloads the frame.
- The `iframe` has a `title`, a height that fits the guest form without inner
  scrolling on desktop, and full width on phones.
- Without JavaScript: the frame shows the guest view, and the tabs degrade to
  plain links to the two demo pages.

### Wedding RSVP demo

Copied from the source snapshot into `projects/wedding-rsvp/demo/`: the RSVP
page, the couple's dashboard page, `css/styles.css`, the JS modules those pages
load, and only the images those pages and that CSS reference.

**The real dashboard's path is banned** (November 3 anti-goal; `check_site.py`
already fails on it). In the demo the dashboard lives at `demo/dashboard/`, and
every path, file name, `id`, and CSS class built on the source's dashboard name
is renamed to use `dashboard`, including its JS module (`js/dashboard.js`).

Changes from the source, kept as small as possible so the code stays
recognizably the shipped code:

1. **Fake database.** A new `js/demo-db.js` exports `createClient()` returning
   an object with `rpc(name, args)` that resolves `{ data, error }` the way
   `supabase-js` does. `rsvp-app.js` and `dashboard.js` change only their
   import line (plus the dashboard renames) to use it. `supabase-config.js` holds obviously fake values
   that pass `isConfigReady()`.
2. **Same rules as the SQL.** `demo-db.js` ports `name_words`,
   `name_word_matches` (exact, 3+ letter prefix, Levenshtein 1 for 4–6
   letters, 2 for 7+), `find_invitees` (every typed word must match, 1–6
   words, exact matches first then by name, at most 10), `get_invitation`,
   `submit_rsvp` (all its validation errors, upsert per invitation), and
   `rsvp_report` (sorted by lowercase name, then event order).
3. **Fictional data.** A fictional couple and about 12 households, seeded on
   first load and stored in one `localStorage` key. Seed data must exercise the
   features: two households sharing a last name (shows the choose-your-
   invitation list), a long name that's easy to mistype (shows typo search),
   seat counts from 1 to 5, a mix of events per household, and some answers
   already in (so the dashboard isn't empty).
4. **Fictional config.** `wedding-config.js` replaced with a fictional couple,
   dates, and generic venues. Keep the three RSVP event slugs.
5. **Scrubbing.** Replace every hard-coded real name, initial, and contact
   name listed in Anti-goals. Remove the header nav links and the seal's home
   link (their target pages don't exist in the demo).
6. **Demo note and `noindex`** on both pages.

### Case study update

Rewrite `projects/wedding-rsvp/index.html` sections from the source snapshot:
per-event RSVPs with seat counts, typo-tolerant name search, the guest list CSV
import script, the security-definer function design, and the tests. Same
sourcing rules as November 3: every claim traceable to the source repo or
`master.md`. The window goes after the header section.

### Home page

Add a **Live demo** badge to the wedding card, styled like the existing
**Internship** marker.

### Checks

Extend `tests/check_site.py`:

- Scan the demo's HTML, JS, and CSS for banned terms (couple names, initials
  as a crest pair, addresses, the Supabase project ref, `supabase.co`, and
  `esm.sh`). Add the source-specific terms to `tests/banned.local.txt`. The
  bare word "supabase" stays allowed, since the demo keeps the file name
  `supabase-config.js`.
- Exempt `projects/*/demo/` from the portfolio page checks (theme attribute,
  nav, case-study structure) but not from link and banned-term checks.
- Assert the demo pages have `noindex` and the demo note.

Add Node tests for `demo-db.js` (`node --test`), covering each SQL rule above,
including every `submit_rsvp` rejection. Port the source's
`rsvp-model.test.mjs`, adjusted for the fictional config.

Extend `tests/screenshots.py` to cover the wedding case study with the window
and both demo pages at 375, 768, and 1280 px.

## What's left to the builder

- Fictional names, dates, venues, and household list (within the seed rules).
- Exact `iframe` heights per breakpoint.
- Whether to self-host the source's Google Fonts.
