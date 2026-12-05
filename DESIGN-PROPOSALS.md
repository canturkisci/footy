# Footytube — Design Proposals

Researched Dec 5, 2026 at Cano's request ("polish the page, look at hoofoot,
learn design patterns, come with proposals"). Nothing here is built yet —
this is the menu, ranked, with a staging order. Sources consulted: hoofoot.net
(design reference), FotMob and Flashscore standings treatments (via search
result page reads and screenshots), SportiCals' image-credits page
(https://sporticals.com/credits), TheSportsDB API docs summaries, Wikipedia /
Wikimedia Commons logo file pages.

---

## A. Current state — honest assessment

**What the page is today** (tools/build_page.py, single inline stylesheet):

- Light "paper" theme (green accent `#157347`), with an automatic dark variant
  via `prefers-color-scheme`. Clean, readable, Librarian-family look.
- Per competition: standings table → zone legend → scorers/assists side-by-side
  → news list → fixtures table → highlights list → notes/sources.
- Strengths: hard data-validation gate; tabular numerals; sticky league nav
  pills; honest notes/sources per section; mobile leaders grid collapses.
- Weaknesses:
  - **No imagery at all.** No crests, no league logos, no thumbnails — the
    page is pure text. Every competitor (hoofoot, FotMob, Flashscore,
    OneFootball) leads with crests; it's the single biggest visual gap.
  - **Zone coloring is nearly absent.** Only a 4px left-edge bar on top-4 rows
    (green) and UCL play-off rows (amber). No relegation zone anywhere, no
    Europa/Conference spots, and the domestic legend literally only says
    "Top four". Flashscore colors *every* meaningful band and names each one
    in a legend ("Champions League", "Europa League", "Relegation —
    Championship"…). Ours undersells information we already have.
  - **No form, no movement.** No last-5 form, no position-change arrows — the
    two columns fans scan first after points (both FotMob and Flashscore
    carry form as W/D/L sequences; Flashscore screenshots show +1/−1 movement
    indicators).
  - **News and highlights are bare link lists.** No source chips, no date
    grouping, no thumbnails. Highlights especially — a video section with no
    pictures.
  - **Fixtures are text rows** ("Home v Away") with no crests and no grouping
    by day/matchday.
  - Section headers are plain text rules — no league identity (hoofoot puts
    the league badge in a rounded square inside a header bar).

## B. Crest coverage status (data/crests.json, Dec 5, 2026)

Pattern: `https://hoofoot.thertstv.com/logos/{id}-{size}.webp` (48/128/192).
62 team IDs mapped. Per competition in *our* tables:

| Competition | Coverage | Gap |
|---|---|---|
| Premier League | 20/20 verified | — |
| Bundesliga | 18/18 in-table verified | — |
| La Liga | ~19–20/20 (file notes Girona/Mallorca absent from hoofoot listings) | verify against table |
| Serie A | 1/20 (Inter, stage-1, **unverified**) | 19 teams |
| Ligue 1 | 1/18 (PSG, stage-1, **unverified**) | 17 teams |
| Süper Lig | 0/18 | all 18 |
| UCL-only clubs | Inter 110, Club Brugge 115, PSG 81 — all stage-1, unverified | re-verify + rest |

## C. League-logo sourcing (researched)

League logos are **not** pullable from hoofoot (inline SVG/CSS). Options seen:

1. **TheSportsDB** — free, crowd-sourced sports DB with a documented API
   (free test key, ~30 req/min) returning league **badge** URLs and team
   badges, hosted on its CDN (r2.thesportsdb.com). Best programmatic fit:
   one source for all 7 league badges *and* a fallback for missing team
   crests (Süper Lig, Serie A). Caveat: crowd-sourced — badge currency
   varies (sponsor variants, e.g. "Serie A Enilive", "Ligue 1 McDonald's"),
   and images remain the leagues' trademarks; personal-page identification
   use is the norm for fan projects, but it's not a license.
2. **Official league sites, hotlinked** — the SportiCals model: they keep
   *no copies* and load each logo from the credited owner site
   (premierleague.com, laliga.com, bundesliga.com, legaseriea.it,
   ligue1.com per their credits page), with a credits page stating logos
   "are trademarks of their owners and appear only to identify competitions
   and teams". Cleanest legally-flavored posture; risk is hotlink breakage
   and finding each asset URL by inspecting the official sites.
3. **Wikipedia / Wikimedia Commons file pages** — e.g. File:Premier League
   Logo.svg exists, but the file page itself marks it **non-free** (fair-use
   rationale for the Wikipedia article only). Commons proper hosts only
   free/PD-simple logos, so coverage of current league marks is patchy.
   Fine as a one-off manual grab for a missing badge; not a pipeline.
4. **Self-host whatever we use** (download into repo `assets/`) — matches how
   the page already works (static, versioned, no runtime dependencies) and
   avoids hotlink rot; the trademark caveat above still applies. Pairs with
   a credits line in the footer, SportiCals-style.

**Recommendation:** try TheSportsDB first for the 7 league badges (one
afternoon, verifiable), self-host the files, footer credit line. Fall back
to official-site assets per league where TheSportsDB's badge is stale.

## D. Proposals (ranked)

### 1. Crests next to team names — standings first, then leaders & fixtures
- **What:** 20–24px crest left of every team name (hoofoot's signature move),
  in standings rows, scorers/assists team labels, and fixture pairings.
- **Pattern from:** hoofoot (crest left of name, everywhere); FotMob /
  Flashscore tables do the same.
- **Effort:** M. **Needs:** crest harvest completion (Serie A, Ligue 1,
  Süper Lig, UCL-only — see §B) + a hosting decision (§C.4: download the
  webp files into `assets/crests/` at build time vs hotlink hoofoot's CDN).
  PL + Bundesliga + La Liga can ship immediately at current coverage.

### 2. Full zone system with a named legend
- **What:** Color every meaningful band, Flashscore-style: UCL league phase
  1–8 / 9–24 play-offs / 25–36 out; domestic Champions League, Europa,
  Conference spots; relegation (bottom 3; Bundesliga 16th = relegation
  play-off; Ligue 1 16th = play-off). Legend under each table naming each
  band in words. Keep it as a left-edge bar + subtle row tint, not
  full-row paint, to stay readable.
- **Pattern from:** Flashscore (named zone legend under every table).
- **Effort:** S–M. **Needs:** nothing new — positions are already in the
  data; it's builder + CSS + a per-league zone map. Fixes today's
  "Top four"-only legend, which is factually incomplete.

### 3. Position-change arrows (▲2 / ▼1 / —) vs yesterday
- **What:** Small movement indicator beside each position, diffed against
  yesterday's edition.
- **Pattern from:** Flashscore / FotMob tables.
- **Effort:** S. **Needs:** nothing new — the builder already archives
  `versions/YYYY-MM-DD.json` daily; diff yesterday's standings by team
  name. Zero crawl change. (First run after shipping shows "—" everywhere
  for one day if no prior file exists for a team.)

### 4. Hoofoot-style dark reskin + league header bars
- **What:** Near-black navy background, lime→cyan gradient accents (kicker,
  nav pills, section rules), and per-competition header bars with the
  league badge in a rounded square beside the league name.
- **Pattern from:** hoofoot, directly — it's the reference Cano picked.
- **Effort:** M (CSS rewrite of the existing stylesheet; structure stays).
  **Needs:** league badges (§C) for the header bars; a decision on whether
  dark *replaces* the light theme or becomes the dark-mode variant only
  (current page auto-switches). My recommendation: hoofoot-dark as the
  single theme — it's a football page, every reference app is dark-first,
  and one theme = one thing to keep consistent.

### 5. Form column — last 5 (W/D/L pills)
- **What:** Five small pills (green W / grey D / red L) at the right of each
  standings row, oldest→newest.
- **Pattern from:** FotMob and Flashscore both carry exactly this; it's the
  most-scanned column in modern tables.
- **Effort:** M–L — the only proposal that needs **new crawl data**: a
  `form` array per team in each league JSON, which means the daily pulls
  must also collect recent results per team. Doable from the same sources,
  but it lengthens every league pull and needs validation rules (exactly
  5 entries, values ∈ {W,D,L}).

### 6. Highlights as thumbnail cards
- **What:** Replace the text list with a card row: thumbnail, match +
  scoreline, source chip. YouTube-sourced items can use the video's own
  thumbnail; non-YouTube items (NBC pages, r/footballhighlights posts) fall
  back to a styled text card.
- **Pattern from:** OneFootball / YouTube-native presentation; hoofoot's
  match cards.
- **Effort:** M. **Needs:** care with the project's verbatim-URL rule —
  thumbnails must derive from the actual video URL already in the data,
  never a searched/guessed one. Non-video links keep today's list style
  inside the card.

### 7. Fixtures grouped by day, with crest pairs
- **What:** Group the calendar by date with a day header; each fixture shows
  crest + home, kickoff (ET), away + crest, instead of "Home v Away" text.
- **Pattern from:** FotMob fixture lists; hoofoot match listings.
- **Effort:** S–M. **Needs:** crest coverage (shared with #1); fixtures
  already carry date + ET time.

### 8. Leaders tables: crest chips + gap-to-leader
- **What:** Team crest beside the club label in scorers/assists, a medal
  accent on rank 1, and a small "−3" gap column behind the leader.
- **Pattern from:** FotMob top-scorer lists; broadcast Golden Boot graphics.
- **Effort:** S. **Needs:** crests (#1); gap is computed from data on hand.

### 9. News reel → dated cards with source chips
- **What:** Each headline becomes a card row: date chip, headline, source
  chip (BBC / ESPN / Football Italia / X account…), grouped under
  "Today / Yesterday" by the snapshot date.
- **Pattern from:** OneFootball news feed; BBC Sport headline lists.
- **Effort:** S. **Needs:** nothing new — date, headline, source, URL are
  already in the data.

### 10. Mobile table polish
- **What:** Sticky table header on scroll; on narrow screens collapse
  GF/GA (keep P W D L GD Pts + form), and freeze the team column during
  horizontal scroll.
- **Pattern from:** Flashscore/FotMob mobile tables (reduced column sets).
- **Effort:** S. **Needs:** CSS only.

## E. Recommended staging

- **Stage 1 — builder-only, no new data (ship first):** #2 zones+legend,
  #3 movement arrows, #9 news cards, #10 mobile polish, #8 leaders chips
  (for leagues with crest coverage). All CSS/builder work against data
  already collected.
- **Stage 2 — imagery:** finish the crest harvest (Serie A → Ligue 1 →
  Süper Lig → UCL-only, re-verifying the three stage-1 IDs), download
  crests into `assets/`, wire #1 everywhere + #7 fixture crests; pull the
  7 league badges via TheSportsDB (§C) and self-host.
- **Stage 3 — identity:** #4 dark reskin with header bars (uses Stage 2
  badges), then #6 highlight cards.
- **Stage 4 — data upgrade:** #5 form column (crawl change + validation).

## F. Open decisions for Cano

1. **Theme:** hoofoot-dark as the only theme, or keep light/dark auto
   with dark restyled? (Recommendation: dark only.)
2. **Image hosting:** self-host crests/badges in the repo (stable,
   versioned) vs hotlink hoofoot/TheSportsDB CDNs (zero repo weight,
   breakage risk). (Recommendation: self-host + footer credits line.)
3. **Form column:** worth lengthening the daily crawl for last-5 form?
   It's the biggest data change on the list. (Recommendation: yes, but
   Stage 4, after the visual work lands.)
4. **Süper Lig crests:** hoofoot's coverage there is unproven — if the
   harvest comes up short, is TheSportsDB the accepted fallback source?
5. **Highlight thumbnails:** cards only where a real video thumbnail
   exists, text cards otherwise — acceptable mix, or all-or-nothing?
