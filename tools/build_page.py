#!/usr/bin/env python3
"""Build Footytube index.html from data/*.json.

Each data file: {league, slug, season, as_of, sources[], standings[], scorers[], assists[], notes}
Validation is a HARD gate: points == 3W+D-points_deduction (default 0), gd == gf-ga, played == W+D+L, and
league totals sum(GF) == sum(GA). Any failure aborts the build.
Usage: python3 tools/build_page.py [YYYY-MM-DD]   (default: as_of from data files)
"""
import json, sys, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["champions-league", "premier-league", "la-liga", "bundesliga",
         "serie-a", "ligue-1", "super-lig"]
# zone highlighting: (set of positions -> css class)
ZONES = {
    "champions-league": {**{i: "z-top" for i in range(1, 9)},
                         **{i: "z-mid" for i in range(9, 25)}},
}
DEFAULT_ZONE = {i: "z-top" for i in range(1, 5)}

def esc(s): return html.escape(str(s))

def load():
    leagues = []
    for slug in ORDER:
        p = ROOT / "data" / f"{slug}.json"
        d = json.loads(p.read_text())
        assert d["slug"] == slug, slug
        rows = d["standings"]
        for r in rows:
            assert r["points"] == 3 * r["won"] + r["drawn"] - r.get("points_deduction", 0), (slug, r)
            assert r["gd"] == r["gf"] - r["ga"], (slug, r)
            assert r["played"] == r["won"] + r["drawn"] + r["lost"], (slug, r)
        assert sum(r["gf"] for r in rows) == sum(r["ga"] for r in rows), slug
        assert len(d["scorers"]) >= 1 and len(d["assists"]) >= 1, slug
        leagues.append(d)
    return leagues

def standings_table(d):
    zones = ZONES.get(d["slug"], DEFAULT_ZONE)
    out = ['<div class="table-shell"><table class="standings"><thead><tr>'
           '<th>#</th><th class="team">Team</th><th>P</th><th>W</th><th>D</th><th>L</th>'
           '<th>GF</th><th>GA</th><th>GD</th><th>Pts</th></tr></thead><tbody>']
    for r in d["standings"]:
        cls = zones.get(r["pos"], "")
        gd = f'+{r["gd"]}' if r["gd"] > 0 else str(r["gd"])
        out.append(f'<tr class="{cls}"><td>{r["pos"]}</td><td class="team">{esc(r["team"])}</td>'
                   f'<td>{r["played"]}</td><td>{r["won"]}</td><td>{r["drawn"]}</td><td>{r["lost"]}</td>'
                   f'<td>{r["gf"]}</td><td>{r["ga"]}</td><td>{gd}</td><td class="pts">{r["points"]}</td></tr>')
    out.append('</tbody></table></div>')
    return "".join(out)

def news_block(d):
    rows = d.get("news") or []
    if not rows: return ""
    items = "".join(
        f'<li><span class="n-date">{esc(r["date"])}</span> '
        f'<a href="{esc(r["url"])}">{esc(r["headline"])}</a> '
        f'<span class="n-src">{esc(r["source"])}</span></li>' for r in rows)
    return f'<div class="news"><h3>📰 News reel</h3><ul>{items}</ul></div>'

def fixtures_block(d):
    rows = d.get("fixtures") or []
    if not rows: return ""
    note = f'<p class="fx-note">{esc(d["fixtures_note"])}</p>' if d.get("fixtures_note") else ""
    out = ['<div class="fixtures"><h3>📅 Calendar — next fixtures</h3>', note,
           '<table><tbody>']
    for r in rows:
        t = f' · {esc(r["time_et"])} ET' if r.get("time_et") else ""
        v = f'<span class="club">{esc(r["venue"])}</span>' if r.get("venue") else ""
        out.append(f'<tr><td class="fx-date">{esc(r["date"])}{t}</td>'
                   f'<td>{esc(r["home"])} v {esc(r["away"])}{v}</td></tr>')
    out.append('</tbody></table></div>')
    return "".join(out)

def highlights_block(d):
    rows = d.get("highlights") or []
    if not rows: return ""
    items = "".join(
        f'<li><span class="hl-match">{esc(r["match"])}</span> — '
        f'<a href="{esc(r["url"])}">{esc(r["title"])}</a> '
        f'<span class="n-src">{esc(r["source"])}</span></li>' for r in rows)
    return f'<div class="highlights"><h3>🎬 Highlights</h3><ul>{items}</ul></div>'

def leaders_table(rows, key, label):
    out = [f'<div class="leaders"><h3>{label}</h3><table><tbody>']
    for r in rows:
        out.append(f'<tr><td class="rk">{r["rank"]}</td><td>{esc(r["player"])}'
                   f'<span class="club">{esc(r["team"])}</span></td>'
                   f'<td class="val">{r[key]}</td></tr>')
    out.append('</tbody></table></div>')
    return "".join(out)

def section(d, as_of):
    srcs = " · ".join(f'<a href="{esc(u)}">{esc(u.split("/")[2])}</a>' for u in d["sources"][:4])
    notes = f'<p class="notes">{esc(d["notes"])}</p>' if d.get("notes") else ""
    if d.get("sections_note"):
        notes += f'<p class="notes">{esc(d["sections_note"])}</p>'
    zone_note = ('<p class="legend"><span class="dot z-top"></span> Round of 16 &nbsp;'
                 '<span class="dot z-mid"></span> Knockout play-offs</p>'
                 if d["slug"] == "champions-league" else
                 '<p class="legend"><span class="dot z-top"></span> Top four</p>')
    return (f'<section id="{d["slug"]}"><div class="section-head"><h2>{esc(d["league"])}</h2>'
            f'<p>{esc(d["season"])} · as of {as_of}</p></div>'
            f'{standings_table(d)}{zone_note}'
            f'<div class="leaders-grid">{leaders_table(d["scorers"], "goals", "Top scorers")}'
            f'{leaders_table(d["assists"], "assists", "Top assists")}</div>'
            f'{news_block(d)}{fixtures_block(d)}{highlights_block(d)}'
            f'{notes}<p class="sources">Sources: {srcs}</p></section>')

def main():
    leagues = load()
    as_of = sys.argv[1] if len(sys.argv) > 1 else leagues[0]["as_of"]
    nav = "".join(f'<a href="#{d["slug"]}">{esc(d["league"].replace("UEFA ", ""))}</a>' for d in leagues)
    nav += '<a href="calendar.html">📅 Calendar</a>'
    leaders_line = " · ".join(
        f'{esc(d["league"].replace("UEFA ",""))}: {esc(d["standings"][0]["team"])} ({d["standings"][0]["points"]} pts)'
        for d in leagues)
    body = "".join(section(d, as_of) for d in leagues)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>FOOTY — Football, kept up with</title>
<link rel="icon" type="image/svg+xml" href="assets/logo.svg">
<link rel="icon" type="image/png" href="assets/logo.png">
<style>
:root{{color-scheme:light dark;--paper:#f4f6f3;--surface:#fff;--surface2:#e9efe9;--ink:#14201a;--muted:#55645a;--line:#ccd6cd;--green:#157347;--amber:#9b5d05}}
@media(prefers-color-scheme:dark){{:root{{--paper:#0f1511;--surface:#18211b;--surface2:#212c24;--ink:#ecf4ee;--muted:#a9bbae;--line:#33453a;--green:#6ed39c;--amber:#f1bf63}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:15px;line-height:1.45}}
.page{{max-width:1080px;margin:0 auto;padding:clamp(18px,4vw,44px)}}
h1{{font-size:clamp(32px,5vw,50px);margin:0;letter-spacing:-.02em}}
.kicker{{color:var(--green);font-weight:600;margin:0 0 6px}}
.brand{{display:flex;align-items:center;gap:9px;margin:0 0 6px}}
.brand img{{width:30px;height:30px}}
.brand .wordmark{{font-weight:800;letter-spacing:.06em;font-size:17px;color:var(--green)}}
.lede{{color:var(--muted);max-width:640px}}
.snapshot{{color:var(--muted);font-size:13px}}
nav{{position:sticky;top:0;background:var(--paper);padding:10px 0;border-bottom:1px solid var(--line);display:flex;gap:8px;flex-wrap:wrap;z-index:5}}
nav a{{color:var(--ink);text-decoration:none;border:1px solid var(--line);background:var(--surface);border-radius:999px;padding:6px 12px;font-size:13px}}
section{{margin-top:40px}}
.section-head{{display:flex;justify-content:space-between;align-items:end;gap:16px;border-bottom:2px solid var(--ink);padding-bottom:8px;margin-bottom:14px}}
.section-head h2{{margin:0;font-size:clamp(24px,3.4vw,34px);letter-spacing:-.02em}}
.section-head p{{margin:0;color:var(--muted);font-size:13px;white-space:nowrap}}
.table-shell{{border:1px solid var(--line);background:var(--surface);overflow-x:auto}}
table{{width:100%;border-collapse:collapse}}
.standings th,.standings td{{padding:7px 10px;text-align:right;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}}
.standings th{{background:var(--surface2);color:var(--muted);font-size:12px}}
.standings td.team,.standings th.team{{text-align:left;font-weight:600}}
.standings .pts{{font-weight:700}}
.standings tr.z-top td:first-child{{box-shadow:inset 4px 0 0 var(--green)}}
.standings tr.z-mid td:first-child{{box-shadow:inset 4px 0 0 var(--amber)}}
.legend{{color:var(--muted);font-size:12px;margin:8px 0 0}}
.dot{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}}
.dot.z-top{{background:var(--green)}}.dot.z-mid{{background:var(--amber)}}
.leaders-grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px}}
@media(max-width:700px){{.leaders-grid{{grid-template-columns:1fr}}}}
.leaders h3{{margin:0 0 8px;font-size:16px}}
.leaders table td{{padding:6px 8px;border-bottom:1px solid var(--line)}}
.leaders .rk{{color:var(--muted);width:26px}}
.leaders .val{{text-align:right;font-weight:700;width:36px}}
.leaders .club{{display:block;color:var(--muted);font-size:12px}}
.notes{{color:var(--muted);font-size:12.5px;margin-top:14px}}
.news,.highlights{{margin-top:16px}}
.news ul,.highlights ul{{list-style:none;padding:0;margin:6px 0 0}}
.news li,.highlights li{{padding:5px 0;border-bottom:1px solid var(--line);font-size:14px}}
.n-date{{color:var(--muted);font-variant-numeric:tabular-nums;margin-right:6px}}
.n-src{{color:var(--muted);font-size:12.5px}}
.hl-match{{font-weight:600}}
.fixtures{{margin-top:16px}}
.fx-note{{color:var(--muted);font-size:12.5px;margin:4px 0 8px}}
.fx-date{{white-space:nowrap;color:var(--muted);font-variant-numeric:tabular-nums}}
.sources{{color:var(--muted);font-size:12px}}
.sources a{{color:inherit}}
footer{{margin-top:48px;border-top:1px solid var(--line);padding-top:16px;color:var(--muted);font-size:12.5px}}
</style>
</head>
<body>
<main class="page">
<div class="brand"><img src="assets/logo.svg" alt="FOOTY logo"><span class="wordmark">FOOTY</span></div>
<h1>Standings, scorers, assists</h1>
<p class="lede">Seven competitions, one page — the tables and the Golden Boot / playmaker races, refreshed daily at 4am ET.</p>
<p class="snapshot">Snapshot · {as_of} (America/New_York) · Leaders — {leaders_line}</p>
<nav>{nav}</nav>
{body}
<footer>Data as of {as_of}. Every standings row is machine-checked before publishing: points = 3×wins + draws − any documented points deduction, goal difference = goals for − against, and total goals for = total goals against across each table. Assists are provider-defined and can differ slightly between sources; known disagreements are flagged in each section's notes. Top-10 lists follow the primary source's ordering inside tie groups.</footer>
</main>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page)
    print(f"Built index.html for {as_of}: {len(leagues)} leagues, "
          f"{sum(len(d['standings']) for d in leagues)} standings rows")

if __name__ == "__main__":
    main()
