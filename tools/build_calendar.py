#!/usr/bin/env python3
"""Build calendar.html — the unified Footytube calendar (Calendar v1).

Reads data/fixtures-all.json (produced by tools/fetch_fixtures.py) and
data/crests.json. The page itself fetches fixtures-all.json at runtime;
this builder only generates the HTML shell + injects the competition
colours and the team->crest-id map.

Views (per CALENDAR-RESEARCH.md): Month = dayGridMonth with block pills
(dayMaxEvents 3), Week = listWeek agenda (NOT a time grid), Day = listDay.
Times are stored in UTC in the JSON and rendered in America/New_York by
FullCalendar. Kickoffs ESPN flags unconfirmed (tbd) render date-only.

Usage: python3 tools/build_calendar.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FC_VERSION = "6.1.15"

# One hue per competition (research section 1.2): used for pills + chips only.
COMPETITIONS = [
    ("champions-league", "Champions League", "#3d5afe", "#ffffff"),
    ("premier-league",   "Premier League",   "#8b2fc9", "#ffffff"),
    ("la-liga",          "La Liga",          "#e85d26", "#ffffff"),
    ("bundesliga",       "Bundesliga",       "#d90429", "#ffffff"),
    ("serie-a",          "Serie A",          "#00897b", "#ffffff"),
    ("ligue-1",          "Ligue 1",          "#a3d426", "#16260a"),
    ("super-lig",        "Süper Lig",        "#8e2434", "#ffffff"),
]
# Fixture (UCL short) names -> crests.json keys, where they differ.
CREST_ALIASES = {"Como": "Como 1907", "Lens": "RC Lens", "Lille": "Lille OSC", "Stuttgart": "VfB Stuttgart"}
CREST_EXCLUDE = set()  # was {"Club Brugge"} — its id 570 verified Dec 5, 2026; exclusion removed

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>FOOTY Calendar</title>
<link rel="icon" type="image/svg+xml" href="assets/logo.svg">
<link rel="icon" type="image/png" href="assets/logo.png">
<script src="assets/fullcalendar/index.global.min.js"></script>
<style>
:root{
  --paper:#0b1017; --surface:#121a26; --surface2:#182233; --ink:#eaf0f7;
  --muted:#93a4ba; --line:#26344a;
  --accent1:#b6f09c; --accent2:#39d0d8;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
  font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:15px;line-height:1.45}
.page{max-width:1180px;margin:0 auto;padding:clamp(16px,3.5vw,36px)}
header.top{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:9px;margin:0 0 4px}
.brand-logo{width:30px;height:30px}
.brand-name{font-weight:800;letter-spacing:.07em;font-size:16px;
  background:linear-gradient(90deg,var(--accent1),var(--accent2));
  -webkit-background-clip:text;background-clip:text;color:transparent}
h1{margin:0;font-size:clamp(28px,4.5vw,42px);letter-spacing:-.02em}
.backlink{color:var(--muted);text-decoration:none;border:1px solid var(--line);
  background:var(--surface);border-radius:999px;padding:6px 14px;font-size:13px;white-space:nowrap}
.backlink:hover{color:var(--ink)}
.meta{color:var(--muted);font-size:13px;margin:8px 0 0}
.meta b{color:var(--ink);font-weight:600}
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:18px 0 14px}
.chip{cursor:pointer;border:1px solid var(--line);background:var(--surface);color:var(--ink);
  border-radius:999px;padding:6px 12px;font-size:13px;display:inline-flex;align-items:center;gap:7px}
.chip .dot{width:10px;height:10px;border-radius:3px;display:inline-block}
.chip .chip-badge{width:18px;height:18px;border-radius:4px;background:#fff;
  padding:1px;object-fit:contain}
.chip.off{opacity:.38}
.chip.static{cursor:default}
#teamSearch{background:var(--surface);border:1px solid var(--line);color:var(--ink);
  border-radius:999px;padding:7px 14px;font-size:13px;min-width:190px}
#teamSearch::placeholder{color:var(--muted)}
#calShell{background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:clamp(10px,2vw,20px)}
footer{margin-top:26px;border-top:1px solid var(--line);padding-top:14px;
  color:var(--muted);font-size:12.5px}
footer a{color:inherit}

/* ---- FullCalendar v6 dark overrides (hoofoot direction) ---- */
.fc{--fc-border-color:var(--line);--fc-page-bg-color:var(--surface);
  --fc-neutral-bg-color:var(--surface2);--fc-list-event-hover-bg-color:var(--surface2);
  --fc-today-bg-color:rgba(57,208,216,.10);--fc-now-indicator-color:var(--accent2);
  color:var(--ink)}
.fc .fc-toolbar-title{font-size:clamp(19px,3vw,26px);letter-spacing:-.01em}
.fc .fc-button{background:var(--surface2);border:1px solid var(--line);color:var(--ink);
  text-transform:capitalize;box-shadow:none}
.fc .fc-button:hover{background:#1f2c42;color:var(--ink)}
.fc .fc-button-primary:not(:disabled).fc-button-active{
  background:linear-gradient(90deg,rgba(182,240,156,.25),rgba(57,208,216,.25));
  border-color:var(--accent2);color:var(--ink)}
.fc .fc-col-header-cell-cushion,.fc .fc-daygrid-day-number{color:var(--muted);text-decoration:none}
.fc .fc-daygrid-day-number{font-size:12.5px}
.fc .fc-daygrid-day.fc-day-today .fc-daygrid-day-number{color:var(--accent2);font-weight:700}
.fc .fc-daygrid-event{border-radius:6px;padding:1px 5px;font-size:11px;line-height:1.5;
  border:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fc .fc-daygrid-more-link{color:var(--muted);font-size:11.5px}
.fc .fc-popover{background:var(--surface2);border:1px solid var(--line);color:var(--ink)}
.fc .fc-popover-header{background:var(--surface);color:var(--ink)}
.fc .fc-list{background:transparent}
.fc .fc-list-day-cushion{background:var(--surface2)}
.fc .fc-list-day-text,.fc .fc-list-day-side-text{color:var(--ink);text-decoration:none}
.fc .fc-list-event td{background:transparent;color:var(--ink)}
.fc .fc-list-event:hover td{background:var(--surface2)}
.fc .fc-list-event-time{color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.fx-crest{width:18px;height:18px;vertical-align:-4px;border-radius:4px;margin:0 5px}
.fx-title{font-weight:600}
.fx-comp{color:var(--muted);font-size:11.5px;margin-left:8px}
.fx-badge{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.05em;
  border-radius:4px;padding:1px 5px;margin-left:8px;vertical-align:1px}
.fx-badge.postponed{background:#d90429;color:#fff}
.fx-badge.tbd{background:var(--surface2);color:var(--accent1);border:1px solid var(--line)}
.fx-postponed .fx-title{text-decoration:line-through;opacity:.65}
.fc .fc-daygrid-event.fx-postponed{opacity:.55;text-decoration:line-through}
.pill-time{font-variant-numeric:tabular-nums;opacity:.85;margin-right:4px;flex-shrink:0}
.fc .fc-daygrid-event .fc-event-main-frame{display:flex;align-items:center;gap:2px;min-width:0}
.pill-crest{width:14px;height:14px;flex-shrink:0;vertical-align:-3px;border-radius:3px}
.pill-dash{opacity:.7;flex-shrink:0}
.pill-abbr{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
@media(max-width:700px){ .fc .fc-toolbar{flex-wrap:wrap;gap:8px} }
</style>
</head>
<body>
<main class="page">
<header class="top">
  <div>
    <div class="brand"><img class="brand-logo" src="assets/logo.svg" alt="FOOTY logo"><span class="brand-name">FOOTY</span></div>
    <h1>Calendar</h1>
    <p class="meta">All seven competitions in one place. <b>All times ET</b> (America/New_York).
      <span id="asOf"></span></p>
  </div>
  <a class="backlink" href="index.html">← Standings &amp; news</a>
</header>

<div class="filters" id="chips"></div>
<div id="calShell"><div id="calendar"></div></div>

<footer>
  Fixtures: ESPN public scoreboard data, rebuilt daily. Kickoff times are shown in
  US Eastern; fixtures marked <b>time TBD</b> have a confirmed date but a kickoff time
  the source has not confirmed yet, so no time is shown rather than a guessed one.
  Postponed matches stay on the calendar, struck through. Calendar engine:
  FullCalendar v__FCVER__ (MIT). Crests via hoofoot. <span id="counts"></span>
</footer>
</main>

<script>
const COMP_COLORS = __COMP_COLORS__;
const COMP_NAMES  = __COMP_NAMES__;
const CRESTS      = __CRESTS__;
const crestUrl = id => id ? `https://hoofoot.thertstv.com/logos/${id}-48.webp` : null;
const timeFmt = new Intl.DateTimeFormat('en-US',
  {hour:'numeric', minute:'2-digit', hour12:true, timeZone:'America/New_York'});

let ALL_EVENTS = [];
const activeComps = new Set(Object.keys(COMP_NAMES));
let teamQuery = '';

function toEvent(fx){
  const c = COMP_COLORS[fx.competition];
  const ev = {
    id: fx.id,
    title: fx.home + ' v ' + fx.away,
    backgroundColor: c.bg, borderColor: c.bg, textColor: c.fg,
    extendedProps: fx,
    classNames: fx.status === 'postponed' ? ['fx-postponed'] : []
  };
  if (fx.tbd || !fx.kickoffUtc){ ev.start = fx.date; ev.allDay = true; }
  else { ev.start = fx.kickoffUtc; }
  return ev;
}

function visibleEvents(){
  return ALL_EVENTS.filter(ev => {
    const fx = ev.extendedProps;
    if (!activeComps.has(fx.competition)) return false;
    if (teamQuery){
      const q = teamQuery.toLowerCase();
      if (!fx.home.toLowerCase().includes(q) && !fx.away.toLowerCase().includes(q)) return false;
    }
    return true;
  });
}

let calendar;
function applyFilters(){
  if (!calendar) return;
  calendar.removeAllEvents();
  calendar.addEventSource(visibleEvents());
}

function crestImg(name){
  const u = crestUrl(CRESTS[name]);
  return u ? `<img class="fx-crest" src="${u}" alt="" loading="lazy" onerror="this.remove()">` : '';
}

function pillCrestImg(name){
  const u = crestUrl(CRESTS[name]);
  return u ? `<img class="pill-crest" src="${u}" alt="" loading="lazy" onerror="this.remove()">` : '';
}

function badges(fx){
  let b = '';
  if (fx.status === 'postponed') b += '<span class="fx-badge postponed">POSTPONED</span>';
  if (fx.status === 'cancelled') b += '<span class="fx-badge postponed">CANCELLED</span>';
  if (fx.tbd) b += '<span class="fx-badge tbd">TIME TBD</span>';
  return b;
}

function buildChips(){
  const wrap = document.getElementById('chips');
  let html = '';
  for (const [slug, name] of Object.entries(COMP_NAMES)){
    const c = COMP_COLORS[slug];
    html += `<button class="chip" data-comp="${slug}"><img class="chip-badge" src="assets/leagues/${slug}.png" alt="" loading="lazy" onerror="this.remove()"><span class="dot" style="background:${c.bg}"></span>${name}</button>`;
  }
  html += `<button class="chip" id="chipAll">All</button><button class="chip" id="chipNone">None</button>`;
  html += `<input id="teamSearch" type="search" placeholder="Filter by team…" aria-label="Filter by team">`;
  wrap.innerHTML = html;
  wrap.querySelectorAll('[data-comp]').forEach(btn => {
    btn.addEventListener('click', () => {
      const s = btn.dataset.comp;
      if (activeComps.has(s)) { activeComps.delete(s); btn.classList.add('off'); }
      else { activeComps.add(s); btn.classList.remove('off'); }
      applyFilters();
    });
  });
  document.getElementById('chipAll').addEventListener('click', () => {
    Object.keys(COMP_NAMES).forEach(s => activeComps.add(s));
    wrap.querySelectorAll('[data-comp]').forEach(b => b.classList.remove('off'));
    applyFilters();
  });
  document.getElementById('chipNone').addEventListener('click', () => {
    activeComps.clear();
    wrap.querySelectorAll('[data-comp]').forEach(b => b.classList.add('off'));
    applyFilters();
  });
  document.getElementById('teamSearch').addEventListener('input', e => {
    teamQuery = e.target.value.trim(); applyFilters();
  });
}

document.addEventListener('DOMContentLoaded', async () => {
  buildChips();
  const res = await fetch('data/fixtures-all.json');
  const data = await res.json();
  ALL_EVENTS = data.fixtures.map(toEvent);
  const asOf = new Date(data.generatedAt);
  document.getElementById('asOf').textContent =
    ' Data as of ' + asOf.toLocaleString('en-US',
      {month:'short', day:'numeric', year:'numeric', hour:'numeric', minute:'2-digit',
       timeZone:'America/New_York'}) + ' ET.';
  const counts = Object.entries(data.competitions || {})
    .map(([s, m]) => `${COMP_NAMES[s] || s}: ${m.count}`).join(' · ');
  document.getElementById('counts').textContent =
    ` ${data.fixtures.length} fixtures this season (${counts}).`;

  calendar = new FullCalendar.Calendar(document.getElementById('calendar'), {
    initialView: 'dayGridMonth',
    timeZone: 'America/New_York',
    headerToolbar: { left: 'prev,next today', center: 'title',
                     right: 'dayGridMonth,listWeek,listDay' },
    buttonText: { today: 'Today', month: 'Month', listWeek: 'Week', listDay: 'Day' },
    views: {
      dayGridMonth: { eventDisplay: 'block', dayMaxEvents: 3 },
      listWeek: { buttonText: 'Week' },
      listDay: { buttonText: 'Day' }
    },
    events: visibleEvents(),
    eventContent: (arg) => {
      const fx = arg.event.extendedProps;
      if (arg.view.type === 'dayGridMonth'){
        const when = fx.tbd || !fx.kickoffUtc ? 'TBD'
          : timeFmt.format(new Date(fx.kickoffUtc));
        return { html: `<span class="pill-time">${when}</span>` +
          `<span class="pill-abbr">${fx.homeAbbr || fx.home}</span>${pillCrestImg(fx.home)}` +
          `<span class="pill-dash">–</span>${pillCrestImg(fx.away)}` +
          `<span class="pill-abbr">${fx.awayAbbr || fx.away}</span>` };
      }
      return { html: `${crestImg(fx.home)}<span class="fx-title">${fx.home} v ${fx.away}</span>${crestImg(fx.away)}` +
                     `${badges(fx)}<span class="fx-comp">${COMP_NAMES[fx.competition] || ''}${fx.round ? ' · ' + fx.round : ''}</span>` };
    }
  });
  calendar.render();
});
</script>
</body>
</html>
"""


def main():
    fx_path = ROOT / "data" / "fixtures-all.json"
    data = json.loads(fx_path.read_text())
    crests = json.loads((ROOT / "data" / "crests.json").read_text())["teams"]
    crest_map = {t: i for t, i in crests.items() if t not in CREST_EXCLUDE}
    for short, full in CREST_ALIASES.items():
        if full in crest_map:
            crest_map[short] = crest_map[full]

    colors = {slug: {"bg": bg, "fg": fg} for slug, _, bg, fg in COMPETITIONS}
    names = {slug: name for slug, name, _, _ in COMPETITIONS}

    page = (TEMPLATE
            .replace("__FCVER__", FC_VERSION)
            .replace("__COMP_COLORS__", json.dumps(colors, ensure_ascii=False))
            .replace("__COMP_NAMES__", json.dumps(names, ensure_ascii=False))
            .replace("__CRESTS__", json.dumps(crest_map, ensure_ascii=False)))
    (ROOT / "calendar.html").write_text(page)

    teams_in_fixtures = {t for f in data["fixtures"] for t in (f["home"], f["away"])}
    with_crest = teams_in_fixtures & set(crest_map)
    print(f"Built calendar.html: {len(data['fixtures'])} fixtures, "
          f"{len(teams_in_fixtures)} teams, {len(with_crest)} with crests, "
          f"excluded crests: {sorted(CREST_EXCLUDE)}")


if __name__ == "__main__":
    main()
