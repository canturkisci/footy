# Unified Football Fixtures Calendar — Deep Research Report

**Researched:** 2026-12-05 (US Eastern). **Context:** personal static GitHub Pages site — plain HTML/CSS/JS generated daily by a Python builder from JSON; no server, no framework, no database. Seven competitions: UEFA Champions League (UCL), Premier League (PL), La Liga, Bundesliga, Serie A, Ligue 1, Turkish Süper Lig. Kickoffs to be shown in the viewer's local time (here: US Eastern).

**Scale check (arithmetic, not a sourced claim):** PL 380 + La Liga 380 + Serie A 380 + Bundesliga 306 + Ligue 1 306 + Süper Lig ~306 + UCL ~189 (144 league-phase + knock-out/play-off ties) ≈ **2,250 matches/season**, i.e. the mission's "~2,500" is the right order of magnitude. Peak density: a normal weekend = 45–55 matches across the 6 domestic leagues; a UCL midweek adds 18 in two nights. A Saturday alone routinely holds 20–30 matches. Every design decision below is driven by that density.

---

## Summary

1. **No major football site ships a real Year/Month-grid calendar as its primary UI.** FotMob, Flashscore, OneFootball and BBC Sport all converge on the same pattern: a **date-navigated, competition-grouped agenda list** (one day at a time, league bands, one row per match). That is the pattern users already understand for football. The winning design for this site is therefore a hybrid: keep the calendar grids the owner wants (Year/Month/Week/Day), but make **Day = agenda list grouped by competition**, **Week = agenda columns/list rather than a 06:00–24:00 time grid** (football kickoffs cluster at 3–5 slots per day; a time grid is mostly empty space), and **Year = mini-months with matchday highlighting/dots, never event text**.
2. **Implementation recommendation: FullCalendar (Standard, MIT, free) via its prebuilt script-tag bundle, pinned to one major version** — it is the only credible library that gives `multiMonthYear` + `dayGridMonth` + `timeGridWeek` + `listDay` in one package, works with no build step, and loads events from a static JSON array/URL. **Runner-up: Schedule-X** — genuinely has a Year Grid view, native dark mode and the best mobile agenda views, but its model is npm/ESM + Temporal (awkward in a no-build static site) and its ecosystem is younger. **Vanilla JS is a defensible v1** for Month+Agenda only, but you would re-implement exactly what FullCalendar already solves (overflow "+N more", popovers, timezone shifting, responsive multi-month). TOAST UI Calendar is effectively abandoned (last release Aug 2022) — do not adopt.
3. **Data recommendation — a stack, because no single free source covers all 7 with kickoff times:**
   - **Primary (6 of 7): football-data.org free tier** — PL, La Liga, Bundesliga, Serie A, Ligue 1 and UCL are all in its 12 free competitions, with UTC kickoff datetimes (`utcDate`) and full-season fixtures in advance; 10 calls/min is ample for a once-daily build. **It does NOT include the Süper Lig on the free tier** — this is the single most important data finding.
   - **Süper Lig + cross-check: ESPN's unofficial scoreboard endpoints** (no key, covers all the big leagues incl. UCL; full-season pulls are possible via year calls) and/or **API-Football Pro ($19/mo)** if the owner ever pays for one source that covers all 7 properly. API-Football's *free* plan is a trap for this use case: in 2026 it only serves seasons 2022–2024, not the current season.
   - **Do NOT build on FotMob data** — its Terms of Use (22 Oct 2026) explicitly prohibit scraping, reproduction and redistribution without written consent. FotMob is a design reference only.
   - football-data.co.uk and openfootball/football.json are useful fallbacks/cross-checks (the latter is CC0 public domain), but neither is reliable enough alone for kickoff *times* across all 7.
4. **Year view:** mini-months (3×4) where a matchday is shown by **coloured dots / background intensity per competition**, clicking a month jumps to Month view and clicking a day jumps to Day view — the pattern used by Ancora Planner, Molten's year view, Schedule-X's Year Grid and FullCalendar's `multiMonthYear`. Add, above the mini-months, a **season-timeline strip (Gantt-style bars Aug→May per competition, with winter-break and UCL-round markers)** — that is information a year view can show that no other view can. Do not try to render 2,250 event chips in Year view.
5. **Biggest pitfalls:** (a) storing local-naïve datetimes instead of UTC instants — one DST boundary (Europe and the US change clocks on different weekends in March/October) silently shifts kickoffs by an hour for 1–3 weeks; (b) TBD/postponed fixtures — model `status` and `kickoffTBD` explicitly and never drop a fixture whose time is missing; (c) a daily rebuild means the page is at most ~24 h stale — stamp "data as of …" on the page and diff match IDs day-to-day so rescheduled matches *move* instead of duplicating.

---

## Findings

### 1. Design Patterns — how the best football sites present multi-competition fixtures

#### 1.1 The convergent pattern (all four big sites)

| Site | Primary navigation | Grouping | Match row | Filters | Source |
|---|---|---|---|---|---|
| **FotMob** *(verified live, 2026-12-05)* | Date bar: `‹  Today ▾  ›` (the ▾ opens a date picker); left rail "Top leagues" with league logos | One collapsible card per competition, header = country flag + "England – Premier League", with a progress count (`1/7` = 1 of 7 played) | Status/time in a narrow left column (`FT`, live minute `65'`, or kickoff `7:30 PM`); home team **right-aligned + crest**, centre score-or-time, away crest + name left-aligned. Matches starting after midnight get a `+1 day` tag | Pills above the list: `Live`, `On TV`, `By time` (re-sorts the whole day chronologically across leagues instead of by league), plus a free-text **Filter** box and "Collapse all leagues" | https://www.fotmob.com/ |
| **Flashscore** *(verified live, 2026-12-05)* | Date box `05/12 SA` with calendar icon and `‹ ›` chevrons | Left rail "PINNED LEAGUES" (pin = favourite); centre list band per competition: light-blue header `ENGLAND: Premier League` + pin icon + "Live Standings" link | Ultra-dense two-line row: star (favourite), status (`Finished`/time/live minute), home and away **stacked on two lines**, scores stacked in one column, **winner in bold**, red-card shown as a small red chip. **No crests in the list** — flags only in the rail | Pills: `ALL / LIVE / ODDS / FINISHED / SCHEDULED` | https://www.flashscore.com/football/ |
| **OneFootball** *(index)* | Calendar with quick jumps: yesterday / today / tomorrow | Fixtures organised **by competition**, each listing shows teams, kickoff time, status, plus league / matchday / round label | Competition-grouped list rows (same family as FotMob) | Three-way toggle: **All / Watch / Live Now** | https://onefootball.com/en/matches |
| **BBC Sport** *(index)* | Horizontal **date strip** across the top (`Today 1 · Wed 2 · Thu 3 · Fri 4 · Sat 5…`); on a single-team page, a month list (Jan 2026, Feb 2026…) | Grouped by competition under the selected date | Crest + team + kickoff time per row; on the all-football page, competition headings with times listed under them | Search box "Enter a team or competition"; footer disclaimer **"All times are UK"** — the anti-pattern to avoid (see §1.5) | https://d33fn5lypxzr2z.cloudfront.net/sport/football/scores-fixtures/2026-12-29 |
| **hoofoot.net** *(verified live, 2026-12-05)* | Date button "Today, Dec 5, 2026" opening a **mini-month popover** (Su–Sa grid, prev/next month, plus prev/next **day** buttons); top nav by **country** (England ▾, Spain ▾, Italy ▾, Germany ▾, France ▾, Europe ▾, All Leagues ▾) | Dark card header per competition: coloured square icon + `ENGLISH PREMIER LEAGUE` / sub-label `LEAGUE`, chevron to expand | (Highlights-first site; its scores section reuses the same grouped-card list) | Competition/country menus are the filter | https://hoofoot.net/ |
| **Google Calendar (sports calendars)** *(index)* | Standard Year/Month/Week/Day/Agenda views; sports fixtures arrive as a subscribed calendar, colour-coded per calendar | One calendar (= one competition/team) = one colour; visibility toggled by ticking calendars in the left rail | Event block = "Team A v Team B" at kickoff slot | Left-rail calendar checkboxes — the direct model for competition filter chips | Timezone behaviour: https://support.google.com/calendar/answer/37064?hl=en-GB |

**Takeaway:** every successful football product treats **competition as the grouping/colour axis and date as the navigation axis**, and none of them tries to show a month grid as the home view. A calendar page that adds Month/Year grids *on top of* that proven agenda core is differentiated; one that replaces the agenda with grids will feel worse than FotMob for the most common job ("what's on today / this weekend?").

#### 1.2 Competition colour-coding — concrete system

Copyable rules distilled from the above:

- **One hue per competition, used in exactly three places:** (1) the left border / header band of the competition group in agenda views, (2) the background of the match pill in Month view, (3) the dot(s) in Year view. Never colour team names or scores — Flashscore/FotMob keep match text neutral and let the *band* carry identity; Google Calendar colours the whole event block because the calendar *is* the competition.
- **Suggested palette (dark-theme-first, colour-blind-safe spacing — hues ≥40° apart, all readable with white text at 12 px):** UCL `#3d5afe`-ish deep blue with a starball-style accent, PL purple `#3d195b`/magenta accent, La Liga red-orange, Bundesliga red, Serie A teal/blue-green, Ligue 1 navy/lime, Süper Lig red/white-derived crimson — i.e. lean on each competition's own brand colour, since users already associate them (FotMob's left rail uses the leagues' own logos for the same reason). Keep a legend that is also the filter (see §1.6).
- **Crests:** FotMob pattern — 16–20 px crest immediately beside each team name, home crest left of the score, away crest right of it (symmetrical "versus" layout). Flashscore proves the opposite choice also works (no crests → ~30% more rows per screen). **Recommendation: crests ON in Day/Week agenda (it's the beauty layer), crests OFF inside Month-cell pills** (a pill holds a 3-letter team code, not a crest: `ARS–CHE 12:30`).

#### 1.3 Month view density and match pills

The arithmetic forces the pattern: a month cell on a busy Saturday must represent 20–30 matches. No design shows them all. What works:

- **Pill format (desktop, cell ≥110 px wide):** solid competition-coloured pill, `eventDisplay:'block'` style (FullCalendar's default for timed events in dayGrid is a *dot + text list-item with no background* — you must opt into block pills explicitly), text = `12:30 ARS v CHE` or `ARS–CHE`, 11 px, one pill per match, **cap at 3 pills + a `+9 more` link** that opens a popover/day view. FullCalendar implements exactly this with `dayMaxEvents: 3` and its "+ more" popover. Sources: https://www.oncord.com/developer/api/controls/data/calendar/ and https://cooladmin.colorlib.com/docs/calendar/ (a worked FullCalendar config: `eventDisplay:'block'`, `dayMaxEvents:3`, `moreLinkText`).
- **Weekday vs weekend asymmetry:** Mon–Fri cells are near-empty except UCL Tue/Wed (18 matches over two nights — still cap-and-overflow) — so pills can be slightly taller/more detailed midweek; don't shrink the design for Saturday and waste the rest of the week.
- **Below ~700 px, abandon pills:** show **up to 3 coloured dots + a count badge** (`●●● 12`) per cell, tap → Day agenda. This is the same responsive swap Schedule-X documents (month-grid is large-screen-only; small screens get month-agenda) — https://schedule-x.dev/docs/calendar/views .

#### 1.4 Week view: time grid vs agenda

- A `timeGridWeek` (Google/FullCalendar style) wastes most of its canvas for football: kickoffs cluster at ~07:30–10:00, 12:30–15:00 and 14:45–17:00 ET, with nothing before/after; and 8 simultaneous Saturday 10:00 ET kickoffs stack into unreadable overlapping blocks in one column.
- **What works instead (and what FotMob's "By time" mode hints at): a 7-column agenda** — one column per day, matches as stacked cards sorted by kickoff, competition colour strip on each card, day header with date + match count (`Sat 6 Dec · 24`). On narrow screens it collapses to a single scrolling agenda grouped by day, then by competition (FotMob/Flashscore day pattern).
- If FullCalendar is used, this is `listWeek`-style rendering or a custom view — or simply accept `timeGridWeek` with `slotMinTime:'07:00'`, `slotMaxTime:'24:00'`, `allDaySlot:false` as the *secondary* week view and make the agenda the default. Be explicit with the owner that "Week" for football ≠ "Week" for meetings.

#### 1.5 Timezone handling

- **Store instants, display local.** Google Calendar's documented model: "When events are created, they're converted into UTC, but you'll always see them in your local time" — and it warns DST transitions are exactly where displays go wrong. Source: https://support.google.com/calendar/answer/37064?hl=en-GB
- FullCalendar's equivalent: with `timeZone:'local'` (the default), an event supplied as `2026-…T…Z` "will be shifted from UTC to local", whereas an offset-less string "will be parsed as if it were local" — i.e. **the same JSON renders differently depending on whether you remembered the `Z`**. Source: https://legacy.fullcalendar.io/v4/timeZone
- **Concrete spec for this site:** JSON stores only `kickoffUtc` (ISO 8601 with `Z`); the page renders with `Intl.DateTimeFormat('en-US',{timeZone:'America/New_York', …})` (or the viewer's own zone via FullCalendar `timeZone:'local'`); the header permanently shows the active zone label, e.g. `All times ET (America/New_York)` — BBC's "All times are UK" footer is the right instinct, but for a US-Eastern audience the label must say the times were *converted*, and a small toggle `ET / local / UTC` is cheap polish. FotMob (verified live) shows e.g. `7:30 PM` for a US audience and tags a match that lands after midnight local with `+1 day` — copy that tag; a 20:45 CET UCL kickoff is 14:45 ET the same day, but a 20:00 Istanbul kickoff in winter is 12:00 ET, and late European games can cross a date line for other zones.
- **The DST trap (state it in the UI spec):** Europe switches clocks on the last Sundays of March/October; the US on the second Sunday of March / first Sunday of November. For 1–3 weeks a year the CET→ET gap is 5 h instead of 6 h. Any hand-rolled "+6 hours" conversion in the Python builder **will** be wrong then. Convert with a tz database (`zoneinfo`) at build time only to *validate*, and do the display conversion in the browser from the UTC instant.

#### 1.6 Filters

- **Competition chips (primary):** a row of 7 toggle chips, each with the competition colour dot + short name (`UCL, PL, La Liga, Bundesliga, Serie A, Ligue 1, Süper Lig`), plus `All / None`. This is Google Calendar's left-rail checkbox model compressed into a chip row, and FotMob's left-rail league list made actionable. Persist in `localStorage`; reflect in the URL hash (`#comp=pl,laliga`) so a filtered view is shareable on a static page.
- **Team filter (secondary):** a single search/select ("Show only: Arsenal") — BBC's "Enter a team or competition" search and FotMob's Filter box are the precedents. With ~140 teams across 7 competitions, a `<input>` + datalist is enough in vanilla/FullCalendar (filter = rebuild the event source array client-side; 2,250 events filter in milliseconds).
- **Status toggles:** Flashscore's `ALL / FINISHED / SCHEDULED` pills map to `Upcoming / Played / All` here — useful once results are in the JSON.

#### 1.7 Mobile behaviour

- Breakpoint ~700 px (Schedule-X's documented internal breakpoint is exactly 700 px, below which it only offers small-screen-compatible views): Month grid → dots+count (tap day → Day agenda); Week agenda columns → single-column day list; Year 3×4 → 1-column stack of mini-months (FullCalendar `multiMonthYear` does this responsively: 3×4 → 2×6 → 1×12). Sources: https://schedule-x.dev/docs/calendar/views , https://fullcalendar.io/docs/multimonth-grid
- Default view on mobile should be **Day (today's agenda)** — that is FotMob/OneFootball's mobile home state — not Month.

---

### 2. Implementation Options for a fully static page

#### 2.1 Comparison table

| Criterion | (a) Vanilla JS from embedded JSON | (b) FullCalendar Standard | (c1) Schedule-X | (c2) TOAST UI Calendar | (c3) Vanilla Calendar Pro |
|---|---|---|---|---|---|
| Views incl. **Year** | DIY everything | ✅ `multiMonthYear` (3×4 grid or 1-col stack), `dayGridYear` also exists in v6 docs ecosystem | ✅ **Year Grid** is a first-class view (click date → compact event list; double-click → Day view) | ❌ Month/Week/Day only | ⚠️ It is a **date picker**, not an event calendar: shows up to 12 months and per-date popups, but no week time-grid / agenda event system |
| Month / Week / Day / List | DIY | ✅ `dayGridMonth`, `timeGridWeek/Day`, `listDay/Week/Month` | ✅ Day, Week, Month grid, Month/Week **agenda**, List | ✅ Month/Week/Day | ❌ (picker views only) |
| Static, no-build fit | ✅ Perfect — it's just your code | ✅ **Prebuilt global bundle via `<script>` tags**: the standard bundle registers daygrid, timegrid, list, multimonth and interaction plugins automatically; also downloadable as a ZIP (v7.1.5 cited in docs) | ⚠️ Documented usage is ESM imports (`@schedule-x/calendar`, `@schedule-x/theme-default`) + Temporal API dates/polyfill — needs a bundler or careful ESM-from-CDN work; clashes with a "plain script tags" site | ✅ UMD bundle exists, but see maintenance | ✅ Script/CDN friendly |
| Theming / dark mode | Total control, total effort | **The known pain point.** v6: override stable `.fc-*` CSS classes + CSS vars — well-trodden but fiddly (event colours, today cell, popover…). v7 (current docs): a formal theme system with 4 stock themes, **dark mode in all themes**, CSS-variable palettes — but v6-style class overrides **break** (hashed internal class names), so you must pin a major version and theme *its* way | ✅ Best-in-class: `isDark:true` flag, `--sx-color-*` CSS variables, default + shadcn themes | ⚠️ Themeable via CSS but you'd be styling abandonware | ✅ Light/dark built in, CSS variables; core JS 16.86 kB gzip, core CSS 3.55 kB gzip (v3.4.0 release notes) |
| License | Yours | **Standard = MIT, free incl. commercial**; Premium (resource/timeline views, from $480/yr) is **not needed** for any view in this project | Core MIT; Premium (€479/yr or €999 lifetime) only for resource view / some plugins — not needed here | MIT | MIT |
| Size (indicative) | ~5–15 kB of your own JS | Core+daygrid simplest case **43 kB min+gzip** (vendor's v4-era figure); a full global bundle with all views is larger — one measured v7.1.2 template integration: 341 kB raw / **96 kB gzip** for JS, loaded only on the calendar page | ~40–60 kB est. (survey estimate) + Temporal polyfill overhead | Large monolith | ~17–25 kB gzip |
| Maintenance in 2026 | Yours | ✅ Actively developed; v7 is the current docs line (v7.1.x), largest ecosystem in the category (~2.4M weekly npm downloads of `@fullcalendar/core` per CoreUI's Aug 2026 count) | ✅ Active, fastest-growing entrant (~94k weekly downloads, 37 locales per survey) — but younger, API still evolving (views/plugins moved between free/premium in v4) | ❌ **Effectively unmaintained**: last npm release v2.1.3 **Aug 2022**, last substantive activity Feb 2023, ~208 unanswered issues; Snyk classifies it Inactive | ✅ Active (v3.4.x, Sep–Nov 2026 releases) — but wrong tool category |
| Timezone support | DIY with `Intl` (doable, error-prone) | ✅ `timeZone:'local'` / named IANA zones built in | ✅ `timezone` config, Temporal-based | Built-in options | Picker-level only |

Sources for this table: FullCalendar vanilla-JS docs https://fullcalendar.io/docs/vanilla-js ; multi-month docs https://fullcalendar.io/docs/multimonth-grid ; v7 upgrade/theme notes https://fullcalendar.io/docs/upgrading-from-v6 ; Schedule-X views https://schedule-x.dev/docs/calendar/views , configuration https://schedule-x.dev/docs/calendar/configuration , theme https://schedule-x.dev/docs/calendar/theme ; library survey (verified 2026-07-02, refreshed Nov 2026) https://research.modelcitizendeveloper.com/survey/1-221/ ; FullCalendar alternatives comparison https://coreui.io/compare/fullcalendar-alternative/ ; TOAST UI status https://simplecalendarjs.com/blog/toast-ui-calendar-discontinued-alternatives ; Vanilla Calendar Pro v3.4.0 https://github.com/uvarov-frontend/vanilla-calendar-pro/releases/tag/v3.4.0 and https://coreui.io/compare/best-javascript-calendar-libraries/

#### 2.2 Recommendation

**Use FullCalendar Standard (MIT), pinned, via the prebuilt script-tag bundle, fed from a static `fixtures.json`.**

- Why it wins here: it is the *only* option that delivers all four requested views — `multiMonthYear`, `dayGridMonth`, `timeGridWeek`, `listDay` — with zero build tooling, which is a hard constraint of this site (Python builder → plain HTML). Event source can be a plain array or a JSON URL; per-event `backgroundColor`/`textColor` gives the competition colour system for free; `extendedProps` carries competition/team/status for the click popover; `dayMaxEvents` + "+ more" solves month density (§1.3); `eventDisplay:'block'` gives solid pills.
- **Pin the major version and choose your theming poison deliberately:** v6 = familiar `.fc-*` CSS overrides, huge corpus of examples, no official dark theme (you write it — for a site that already has its own CSS, this is often *less* work). v7 = proper theme API + dark mode in stock themes, but a young theming surface and hashed classes if you try to cheat. For a heavily custom-designed personal site, **v6.1.x with a hand-written dark stylesheet is the lower-risk aesthetic choice; v7 if the owner prefers stock themes (e.g. Monarch) with palette variables.** Either way: vendor the files into the repo (don't depend on a CDN at runtime), load them only on the calendar page.
- Trade-offs accepted: ~50–100 kB gzip JS on one page; FullCalendar's week view is a time grid (mitigate per §1.4 — make an agenda/list view the default "Week"); its Year view shows mini-months with tiny event marks, not a designed density view (mitigate per §4 — customise or overlay your own year summary).

**Runner-up: Schedule-X.** Pick it instead if the owner is willing to add one ESM/bundler step (or load ESM from a CDN and accept that dependency): you gain a true Year Grid with per-day indicator dots (`yearGridOptions.nEventIndicatorsPerDay`), first-class mobile agenda views, and a one-flag dark mode with clean CSS variables — arguably a better *visual* fit out of the box. You lose: FullCalendar's maturity, the script-tag simplicity, and you take on Temporal-API date handling throughout your JSON pipeline.

**Vanilla JS** remains the fallback if the owner wants zero dependencies and is willing to drop to two views (Month dots/pills + Agenda) in v1 — everything else (overflow popovers, keyboard nav, tz shifting) becomes hand-rolled code that must be maintained. **TOAST UI: rejected (abandoned). Vanilla Calendar Pro: rejected for this job (it's a date picker — a good *mini-calendar date-jump widget*, not the calendar itself).** Also considered in surveys: EventCalendar (vkurko) — MIT with free resource views, Svelte-based; credible but smaller ecosystem and no advantage over FullCalendar for this use case.

---

### 3. Data — full-season fixtures for all 7 competitions

#### 3.1 Comparison table

| Source | Covers all 7? | Kickoff times? | Full season in advance? | Free-tier limit | Republication / ToU for a personal page |
|---|---|---|---|---|---|
| **football-data.org** (v4 REST, key required) | **6/7 on free** — free 12 competitions are: UCL, PL, La Liga, Bundesliga, Serie A, Ligue 1, Eredivisie, Primeira Liga, Championship, Brazil Série A, World Cup, Euros. **Süper Lig (`TSL`, id 2070) exists in the catalogue but is NOT in the free tier** (paid: Standard €49/mo = 30 comps, Advanced €99 = 50, Pro €199 = 100) | ✅ `utcDate` per match (UTC instant — exactly what §1.5 needs); free tier scores/schedules are *delayed*, which is irrelevant for a daily fixtures build | ✅ Fixtures for the whole current season are exposed (current season only on free) | **10 calls/min**, no daily cap — a daily build needs ~7 calls (one per competition) | Terms (per a 2026 provider-evaluation that read them): key is scoped to **one application**, must stay confidential (fine — it's used in the Python builder, never shipped to the browser), **visible attribution required** ("Football data provided by the Football-Data.org API"), and data may no longer be referenced after cancellation. No commercial-use ban found by a second project that read the terms. Add the attribution line to the page footer. |
| **ESPN unofficial scoreboard** (`site.api.espn.com/apis/site/v2/sports/soccer/{league}/scoreboard`) | ✅ in practice — slugs verified for `eng.1, esp.1, ita.1, ger.1, fra.1, uefa.champions`; an `all` sweep per date also exists. (Süper Lig slug not verified in the sources read — see Could not verify.) | ✅ Full datetimes per event | ✅ **Yes, with technique:** `dates=YYYY` / `dates=YYYYMM` calls return a season in a handful of calls (one tutorial pulled all 380 PL matches from two year calls) — **but** responses are **silently capped at 100 events unless you pass `limit=`**, and the `dates=YYYYMMDD-YYYYMMDD` range form was **retired in Sep 2026 (now HTTP 400)** | No key, no published limit (empirically ~1 req/s/IP soft limit reported) | **Grey:** undocumented, unofficial, no SLA, no published terms for the JSON endpoints; schema can change/disappear without notice (and demonstrably did, Sep 2026). Acceptable as a *secondary/cross-check* feed for a personal page; risky as the sole source. |
| **API-Football** (API-Sports) | ✅ 1,200+ leagues incl. Süper Lig, all endpoints on every plan | ✅ Fixture timestamps (UTC) + timezone field | ✅ On paid plans. **Free plan trap:** API-Football's own 2026 tutorial states free access covers seasons **Year−4 → Year−2 (2022, 2023, 2024)** — the *current* season is not available free | Free: **100 req/day**, 10/min. Pro **$19/mo = 7,500 req/day** — the cheapest single paid source covering all 7 | Provider terms restrict raw-data redistribution (per third-party attribution pages: "Raw public API redistribution prohibited") — displaying fixtures in your own UI is the normal licensed use; don't republish the raw JSON feed as a dataset. Keep the key server-side (builder-only). |
| **FotMob** (website / unofficial `/api/data/…` endpoints) | ✅ All 7 and far more; `matches?date=YYYYMMDD` per-day and per-league fixtures endpoints exist unofficially | ✅ | League endpoints expose season fixtures | No official API/key | ❌ **Prohibited.** Terms of Use (22 Oct 2026): "Use of the data… including but not limited to scraping, reproduction, redistribution, or commercial purposes, without the express written consent of FotMob is strictly prohibited"; automated/bulk retrieval is forbidden. **Design reference only — do not ingest.** Source: https://www.fotmob.com/tos.txt |
| **TheSportsDB** | ✅ Broad crowdsourced coverage incl. all 7 leagues | ⚠️ Date + time fields exist but crowdsourced completeness varies; data "can be incomplete or late" | ⚠️ `eventsseason` returns a season — but **free v1 caps results (15 rows for a season's fixtures, 3 rows for a day)**; premium v2 `schedule/league` raises the cap to 3,000 | Free: 30 req/min (test key `123`); Premium **$9/mo**: 100 req/min, v2 API, 2-min livescores | Best used for what it's genuinely good at: **team badges/artwork** and metadata. As the primary fixtures engine for 2,250 matches, the free row caps make it impractical; premium is cheap but data quality is crowdsourced. Sources: https://sportdex.net/providers/the-sports-db/ , https://cdn.kickoffapi.com/switch-from-thesportsdb.html |
| **football-data.co.uk** (CSV downloads) | **6/7-ish:** main CSVs cover PL (`E0`), La Liga (`SP1`), Serie A (`I1`), Bundesliga (`D1`), Ligue 1 (`F1`) **and Turkey (`T1`)** — but **no Champions League** in the main league list | ⚠️ Its documented core is **results + odds** (`Date, HomeTeam, AwayTeam, FTHG, FTAG…`); it is a results archive updated **twice weekly**, not a forward fixtures service with reliable kickoff times | ❌ Results-oriented; season CSVs are the record of the season, not a dependable advance schedule source | Free CSV download, no key, URL pattern `mmz4281/{season}/{code}.csv` | A usage-rights review notes its policy restricts free downloads to **personal or academic use** (commercial users directed elsewhere) — fine for this personal page, but it's the wrong tool for advance fixtures anyway. Sources: https://github.com/withqwerty/football-docs/blob/HEAD/docs/free-sources/overview.md , https://www.rubydoc.info/gems/footballdata-12xpert/0.0.1 |
| **openfootball / football.json** (bonus — not in the mission list, but highly relevant) | Partial: `en.1, es.1, de.1, it.1, fr.1` JSON files + UCL in the wider org; **no Süper Lig** in football.json's listed leagues | ⚠️ Match objects have `date` and `time` fields, but times are community-maintained and may lag | ✅ Full-season files per league, raw-GitHub URLs, no key | None (GitHub raw) | ✅ **CC0 public domain — "use as you please with no restrictions whatsoever."** Caveat from its own README: JSON is auto-regenerated daily (05:00 UTC) from Football.TXT sources, but the upstream TXT has **no automatic daily update** — community lag is possible. Ideal cross-check / fallback, not sole source. Source: https://github.com/openfootball/football.json/blob/HEAD/README.md |

Other sources consulted for limits/pricing corroboration: https://sportsapis.dev/apis/football-data-org , https://www.thestatsapi.com/blog/football-data-org-free-tier-limits-2026 , https://www.thestatsapi.com/blog/free-football-api-alternatives , https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football , https://sportsdatatutorials.com/tutorials/pull-live-soccer-results-from-espn.html , https://github.com/banozz0/acca-tracker/blob/HEAD/knowledge/data-sources.md , football-data.org league-code lookup (TSL = 2070) https://docs.football-data.org/general/v4/lookup_tables.html , football-data.org terms analysis https://github.com/themompfdie/smart-sports-calendar/blob/HEAD/docs/provider-evaluation.md

#### 3.2 Recommended data stack

```
DAILY PYTHON BUILDER
 1. football-data.org (free key, builder-only)
    GET /v4/competitions/{CL,PL,PD,BL1,SA,FL1}/matches?season=YYYY
    → 6 competitions, full season, utcDate + status + lastUpdated   [~6 calls, limit is 10/min]
 2. ESPN unofficial scoreboard — Süper Lig season pull
    site.api.espn.com/.../soccer/{tur-slug}/scoreboard?dates=YYYY&limit=1000  (×2 years per season)
    + same calls as a CROSS-CHECK for the other 6 (diff kickoffs vs source 1; log disagreements)
 3. (Optional, if ESPN Süper Lig proves flaky) API-Football Pro $19/mo for TSL only — or accept
    TheSportsDB Premium $9/mo. Decide after 2–3 weeks of observing step 2's reliability.
 4. Normalise → one fixtures.json: {id, comp, home, away, kickoffUtc, status, venue?, round/matchday,
    kickoffTBD, lastUpdated, source}
    + crests: local/static crest files keyed by a canonical team table in the repo
      (do NOT hotlink FotMob/Flashscore crest CDNs — same ToU problem as their data).
 5. Page footer: "Fixtures: football-data.org · ESPN · Data as of <build timestamp ET>"
```

Why this stack: it is **€0**, covers all 7 today, every kickoff is a true UTC instant, the primary source is a documented API whose terms a personal page can actually comply with (attribution + builder-only key), and the unofficial source is confined to the one competition the documented API won't give away free — where its failure mode (a missing Süper Lig week) is visible and non-fatal. If the owner later pays for exactly one thing, **API-Football Pro ($19/mo)** collapses steps 1–2 into one documented source for all 7 (7 calls/day out of 7,500).

**Advance vs near-term summary:** football-data.org and API-Football (paid) expose the *whole season* as soon as fixtures are published (domestic leagues: summer; UCL league phase: after the draw, knockouts progressively — see §5). ESPN exposes the whole season too, but only via the year/month call technique above. FotMob/TheSportsDB league pages show full seasons in their UIs, but ToU (FotMob) and row caps (TheSportsDB free) block programmatic use. football-data.co.uk is backwards-looking.

---

### 4. Year View specifically

**What real products do (examples found):**

- **Ancora Planner — 12-Month Year View:** twelve mini-month cards in a **3×4 grid**; each card has month header, weekday initials, today's date as a filled circular badge, the current month outlined in the accent colour, and **"activity density dots" under date numbers** — explicitly described as "an instant visual heat map of your schedule… without slowing down performance", loaded from a "lightweight summary index". Tapping a month card opens Month view; from there a date opens Day view. Source: http://ancoraplanner.com/help/article/navigating-year-view-overview
- **Molten (shadcn) Year view:** twelve small month grids; "under each date, **a dot for every event colour on that day, up to three**, in the order the day's events start"; clicking a day opens **one shared popover** for the whole year listing that day's events (so the year never mounts hundreds of popovers); month names open Month view; months render 2-per-row on phone, up to 6 on wide screens. Source: https://time.molten.sh/docs/react/views/year
- **Schedule-X Year Grid:** same family — per-day event indicators with a configurable cap (`nEventIndicatorsPerDay`, example value 3), click a date → compact list of that day's events, double-click → Day view. Source: https://schedule-x.dev/docs/calendar/views and https://schedule-x.dev/docs/calendar/configuration
- **Heatmap variant (DayFlow):** a "grid" year mode using **heatmap intensity colours for event density** — cell background, not dots. Source: https://calendar.dayflow.studio/changelog
- **FullCalendar `multiMonthYear`:** 3×4 mini-months (→2×6→1×12 responsive) — structurally identical, but it tries to render actual (tiny) events in the mini cells, which at football density becomes noise; if used, strip it to dots/highlighting via custom cell content. Source: https://fullcalendar.io/docs/multimonth-grid

**The sensible Year view for ~2,250 matches (recommendation):**

1. **Top strip — season timeline (the unique value of Year view):** 7 horizontal Gantt-style bars, Aug → May/Jun, one per competition in its colour, showing: season start/end, **winter breaks** (Bundesliga's long break, Süper Lig's break, Ligue 1's short break — render as a gap), international breaks (shared hatched bands across all rows), and UCL phase markers (league phase Sep–Jan, play-offs Feb, knock-outs Mar–May, final). This answers "when is football on / when are the dead weeks?" at a glance — no other view can.
2. **Main area — 12 mini-months (3×4 desktop, 1-col stack mobile):** each day cell shows **either** up to 3 competition-coloured dots (Molten/Schedule-X pattern — dot order = first kickoff order) **or**, on days with >6 matches (most Saturdays), a **filled background whose intensity scales with match count** (heatmap pattern) plus the count on hover/tap. Weekend columns get a subtle background tint — football is a weekend sport and the eye should find Saturdays instantly. Today = filled circle; selected day = outline.
3. **Interaction:** click month name → Month view; click day → Day agenda (or a single shared popover listing that day's matches grouped by competition, Molten-style, with a "Open day →" link). **No event text, no crests, no pills in Year view — ever.** Respect the competition filter chips in Year view too (dots for filtered-out competitions disappear — this makes the year heatmap genuinely useful per-competition, e.g. "show me only UCL nights").
4. **Performance:** render Year from a precomputed per-day summary (`{date: {count, comps:[…]}}` — ~300 entries) generated by the Python builder, not from the 2,250-event array. Ancora's "lightweight summary index" is exactly this.

---

### 5. Pitfalls

1. **Timezone conversion errors.** (a) Never store a kickoff as a naïve local string: football-data.org gives `utcDate`, API-Football gives a UTC timestamp, ESPN gives ISO datetimes — normalise all to one UTC instant at ingest. (b) Never hand-convert with fixed offsets in the builder (the March/October DST-mismatch weeks, §1.5). (c) Beware the *date* shifting, not just the hour: a 21:00 Istanbul kickoff is 13:00/14:00 ET same day, but a Sunday-night European game can be a different *calendar day* in other zones — group matches by their **viewer-local date**, computed in the browser, never by the UTC date baked into the JSON. FotMob's `+1 day` tag exists precisely because of this. (d) If FullCalendar is used, remember its documented rule: offset-less strings are parsed as local — so the JSON must always carry the `Z`.
2. **TBD kickoff times.** Early-season and cup/UCL knock-out fixtures are often published with a date but no confirmed time (TV picks pending; UCL knock-out ties don't exist until the previous round ends). Schema must allow `kickoffUtc: null, kickoffTBD: true` and render such matches as a **date-only entry** ("Sat 14 Feb · time TBD") pinned to the top of that day — silently dropping them or inventing 15:00/12:00 placeholders are both worse. Expect the UCL calendar to *grow* during the season (league phase in Aug/ Sep; play-off/knock-out fixtures appear round by round).
3. **Postponed / rescheduled matches.** Statuses exist in the primary source (football-data.org match `status` includes e.g. SCHEDULED / TIMED / IN_PLAY / FINISHED / **POSTPONED** / SUSPENDED / CANCELLED — treat the full enum defensively). Rules: key every fixture by the **provider match ID**, diff daily — a rescheduled match must *move* (same ID, new `utcDate`), never duplicate; render POSTPONED matches struck-through in place with a "Postponed" badge rather than deleting them (users looking for a vanished match assume a bug); keep a `lastUpdated` per match and surface "fixture changed" in the build log.
4. **Irregular schedules.** UCL is Tue/Wed midweek (plus a Thursday-heavy opening week in the current format and January league-phase rounds); domestic leagues pause for international breaks (Sep/Oct/Nov/Mar) and winter breaks of *different lengths per league* (Bundesliga ~3–4 weeks, Süper Lig has a winter break and has historically paused for other reasons, PL has none but has split weekends); Süper Lig also has an odd team count in some seasons → byes and midweek catch-up rounds; Turkish and French schedules shift for cup/European congestion. Consequence: **never generate fixtures from a round-robin template** — always ingest; and the Year timeline (§4) should show breaks rather than implying a uniform season.
5. **Keeping a static page fresh with a daily rebuild.** (a) The page is a snapshot: stamp **"Data as of Sat 5 Dec, 11:00 ET · next update tomorrow"** on it (FotMob-style honesty beats pretending to be live). (b) Build atomically: fetch all sources first; if a source fails, **keep yesterday's data for that competition** and flag it in the build log rather than publishing an empty competition. (c) Cache-bust `fixtures.json` (build-hash query or filename) or GitHub Pages' CDN will serve yesterday's file against today's HTML. (d) Validate at build time with sanity checks — expected match counts per competition (380/380/380/306/306/~306/~189), no duplicate IDs, no kickoffs outside Aug–Jun, every team in the canonical team table (name drift between sources — e.g. "Man United" vs "Manchester United" — is the #1 silent data bug when merging two feeds; map by provider team ID, not by name string). (e) Scores: a daily build means results appear up to a day late — acceptable for a *fixtures calendar*, and the page should be positioned as fixtures-first.
6. **Rights hygiene.** Crests and league logos are trademarks: hotlinking FotMob/Flashscore image CDNs imports their ToU problem; prefer locally stored crest files the owner already uses elsewhere on the site, or TheSportsDB artwork (its stated purpose). Add provider attribution (required by football-data.org) and a "fixtures subject to change" note (BBC's disclaimer pattern).

---

## Recommended Design (consolidated spec)

**Page chrome (all views):** header with site title + view switcher segmented control `[Year | Month | Week | Day]` + `Today` button + `‹ ›` steppers (step = view unit) · second row: 7 competition filter chips (colour dot + name, toggle, persisted in localStorage + URL hash) + team search box + timezone label/toggle (`ET ▾`) · footer: attribution + "Data as of …".

| View | Layout |
|---|---|
| **Year** | Season-timeline Gantt strip (7 competition bars, breaks + UCL phases) on top; below, 3×4 mini-months: matchday dots (≤3, competition colours) / heat intensity + count on heavy days, weekend tint, today badge; click month → Month, click day → Day. Fed by a per-day summary JSON. |
| **Month** | Classic 7-col grid, Mon- or Sun-start (pick Sun-start for a US audience, be consistent site-wide). Desktop: ≤3 solid competition-coloured pills per cell (`12:30 ARS–CHE`) + `+N more` popover. Mobile (<700 px): dots + count badge only. Out-of-month days dimmed; today ringed; UCL midweek cells get no special casing — the blue pills do the talking. |
| **Week** | **Agenda columns, not a time grid:** 7 day-columns, each a stack of match cards (colour strip, kickoff ET, crests + names, competition tag, round). Mobile: single column grouped by day → competition. (Optional secondary: FullCalendar `timeGridWeek` 07:00–24:00 for purists.) |
| **Day** | The FotMob/Flashscore pattern, perfected: competition-grouped agenda — coloured band header (logo + name + `3 matches`), rows = kickoff ET left, home right-aligned + crest, score/time centre, crest + away; TBD matches in a dashed "time TBC" style; postponed struck through with badge; after-midnight-local matches tagged `+1 day` where relevant. Empty day = friendly empty state + "next matchday →" jump link. |

**Colour system:** one brand-derived hue per competition (§1.2), used only for chips, bands, pill backgrounds and year dots; text always neutral; dark theme first (hoofoot proves the dark + neon-accent look suits this content), with the palette checked for white-text contrast at 11–12 px.

## Recommended Implementation Route

- **Primary: FullCalendar Standard (MIT), pinned major version, vendored prebuilt bundle, `fixtures.json` event source.** Views: `multiMonthYear` (customised toward dots/summary), `dayGridMonth` (`eventDisplay:'block'`, `dayMaxEvents:3`), agenda-style Week via `listWeek`/custom view + optional `timeGridWeek`, `listDay` customised into the grouped Day agenda (or a hand-rendered Day view fed by the same JSON — the Day agenda is simple enough that hand-rendering it gives the best FotMob-like result while FullCalendar handles the hard grids). Filters = rebuild the event array client-side from chip state.
- **Runner-up: Schedule-X** — better native Year Grid + dark mode + mobile agendas, rejected (narrowly) because it wants ESM/Temporal tooling in a deliberately no-build site and its API/premium boundaries are still moving. Revisit if the site ever adopts a bundler.
- **Rejected:** TOAST UI Calendar (abandoned since 2022/23), Vanilla Calendar Pro (date picker, not an event calendar), pure-vanilla for all four views (reinvents overflow/popover/tz logic; acceptable only as a Month+Day v1).

## Recommended Data Source Stack

football-data.org free (6 competitions, documented, attribution) **+** ESPN unofficial (Süper Lig + cross-check for all) **+** openfootball/football.json (CC0 fallback/cross-check) → normalised `fixtures.json` (UTC instants, provider IDs, status, TBD flag). Paid escape hatch, in order: API-Football Pro $19/mo (all 7, one source) → TheSportsDB Premium $9/mo (artwork + backup fixtures). **Never FotMob as a data source (ToU).** Full comparison in §3.1.

## Phased Build Plan

**v1 — shippable quickly (days, not weeks):**
1. Builder: football-data.org pull for 6 competitions + ESPN Süper Lig pull → `fixtures.json` + per-day year-summary JSON; sanity checks (counts, IDs, team map); "data as of" stamp; fail-soft per competition.
2. Page: FullCalendar vendored, Month view (pills, `dayMaxEvents:3`) + Day agenda (hand-rendered, grouped by competition) + competition chips + team search + ET rendering from UTC via `Intl`. Attribution footer.
3. Ship with Month as default on desktop, Day (today) on mobile.

**v2 — the full calendar (following iteration):**
4. Week agenda columns view. 5. Year view: mini-month dots/heat + season-timeline Gantt strip. 6. Timezone toggle (ET / browser-local / UTC), `+1 day` tags, TBD/postponed rendering polish, URL-hash filter sharing.

**v3 — polish (optional):**
7. Click-match popover (venue, round, broadcaster if a source provides it, link to the competition page/highlights on the main site), .ics export per competition/team (generate static .ics files in the builder — a natural static-site feature), "Sync to calendar" links, print stylesheet, keyboard navigation audit.

---

## Could not verify / open questions

- **ESPN Süper Lig slug and season-pull reliability:** sources verified ESPN slugs for eng/esp/ita/ger/fra/uefa.champions and the `all` sweep, but no source read in this session named the Turkish slug or tested a full Süper Lig season pull. The builder's first run must confirm it (fallback: API-Football Pro or TheSportsDB Premium for TSL only).
- **football-data.co.uk kickoff-time column:** its documented CSV schema in the sources read is results-focused (`Date` + scores/odds); whether current-season files carry a reliable `Time` column for *future* fixtures was not established — another reason it is not in the recommended stack.
- **FullCalendar exact bundle size for the v7 global bundle with all views:** the 43 kB figure is the vendor's v4-era simplest-case number and the 96 kB gzip figure is a third-party v7.1.2 template measurement; measure the actually-vendored files at build time.
- **Schedule-X current version/premium boundaries:** its docs pages read are dated Aug 2025 and its v4 release moved some features behind Premium; the views relied on here (Year Grid, agendas, list) are documented as core, but re-check at adoption time.
- **football-data.org free-tier "delayed schedules":** the delay magnitude for *fixture changes* (vs scores) is not quantified in sources; the daily-diff approach in §5 makes this mostly moot.
- The mission did not specify light vs dark theme for the existing site, nor Sun- vs Mon-start weeks; the report assumes dark-first design and flags week-start as an owner choice (§2/Design).

## Sources

**Verified live in the research browser (2026-12-05):**
- FotMob — https://www.fotmob.com/
- Flashscore — https://www.flashscore.com/football/
- hoofoot.net — https://hoofoot.net/

**Via web index (2026-12-05):**
- BBC Sport scores & fixtures — https://d33fn5lypxzr2z.cloudfront.net/sport/football/scores-fixtures/2026-12-29
- OneFootball matches — https://onefootball.com/en/matches
- Google Calendar timezone help — https://support.google.com/calendar/answer/37064?hl=en-GB
- FullCalendar multi-month docs — https://fullcalendar.io/docs/multimonth-grid
- FullCalendar vanilla JS docs — https://fullcalendar.io/docs/vanilla-js
- FullCalendar v7 upgrade/theming — https://fullcalendar.io/docs/upgrading-from-v6
- FullCalendar timezone docs (v4) — https://legacy.fullcalendar.io/v4/timeZone
- FullCalendar month config examples — https://cooladmin.colorlib.com/docs/calendar/ ; https://www.oncord.com/developer/api/controls/data/calendar/
- Schedule-X views — https://schedule-x.dev/docs/calendar/views ; configuration — https://schedule-x.dev/docs/calendar/configuration ; theme — https://schedule-x.dev/docs/calendar/theme
- JS calendar library survey — https://research.modelcitizendeveloper.com/survey/1-221/
- FullCalendar alternatives comparison — https://coreui.io/compare/fullcalendar-alternative/
- TOAST UI Calendar status — https://simplecalendarjs.com/blog/toast-ui-calendar-discontinued-alternatives
- Vanilla Calendar Pro — https://github.com/uvarov-frontend/vanilla-calendar-pro/releases/tag/v3.4.0 ; https://coreui.io/compare/best-javascript-calendar-libraries/
- Ancora year view — http://ancoraplanner.com/help/article/navigating-year-view-overview
- Molten year view — https://time.molten.sh/docs/react/views/year
- DayFlow changelog (year heatmap) — https://calendar.dayflow.studio/changelog
- football-data.org review — https://sportsapis.dev/apis/football-data-org ; free-tier limits — https://www.thestatsapi.com/blog/football-data-org-free-tier-limits-2026 ; league codes (TSL 2070) — https://docs.football-data.org/general/v4/lookup_tables.html ; terms analysis — https://github.com/themompfdie/smart-sports-calendar/blob/HEAD/docs/provider-evaluation.md
- API-Football — https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football ; https://www.thestatsapi.com/blog/free-football-api-alternatives
- ESPN unofficial API — https://sportsdatatutorials.com/tutorials/pull-live-soccer-results-from-espn.html ; https://github.com/banozz0/acca-tracker/blob/HEAD/knowledge/data-sources.md
- FotMob Terms of Use — https://www.fotmob.com/tos.txt
- TheSportsDB — https://sportdex.net/providers/the-sports-db/ ; https://cdn.kickoffapi.com/switch-from-thesportsdb.html
- football-data.co.uk — https://github.com/withqwerty/football-docs/blob/HEAD/docs/free-sources/overview.md ; https://www.rubydoc.info/gems/footballdata-12xpert/0.0.1
- openfootball football.json — https://github.com/openfootball/football.json/blob/HEAD/README.md
