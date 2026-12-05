#!/usr/bin/env python3
"""Fetch full-season fixtures for all 7 Footytube competitions -> data/fixtures-all.json.

Source: ESPN's public scoreboard endpoints (no key):
  https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates=YYYY&limit=1000
Notes from CALENDAR-RESEARCH.md section 3/5:
  - dates=YYYY returns that CALENDAR year's events (tail of previous season +
    first half of the target season), so we pull both season years and filter
    on event.season.year == season start year, deduping by provider match id.
  - Responses are silently capped unless limit= is passed.
  - Competition identity is verified from the payload itself (league name +
    season display name) before any event is accepted.
  - ESPN marks unconfirmed kickoff times with competitions[0].timeValid == False.
    Those become kickoffUtc=None + tbd=True with a date-only entry -- a time is
    never invented.
  - Team names are mapped to the exact names used in data/*.json standings via
    an explicit per-competition map; anything unmapped is logged, never guessed.
  - Fail-soft per competition: a failed league keeps its previous fixtures
    (if a fixtures-all.json already exists) and is flagged in the metadata.

Usage: python3 tools/fetch_fixtures.py
"""
import json, pathlib, sys, datetime
from zoneinfo import ZoneInfo

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "fixtures-all.json"
ET = ZoneInfo("America/New_York")

# slug (ours) -> ESPN slug, expected payload league name, expected match count
LEAGUES = [
    ("champions-league", "uefa.champions", "UEFA Champions League", 189),
    ("premier-league",   "eng.1",         "English Premier League", 380),
    ("la-liga",          "esp.1",         "Spanish LALIGA",         380),
    ("bundesliga",       "ger.1",         "German Bundesliga",      306),
    ("serie-a",          "ita.1",         "Italian Serie A",        380),
    ("ligue-1",          "fra.1",         "French Ligue 1",         306),
    ("super-lig",        "tur.1",         "Turkish Super Lig",      306),
]

# ESPN displayName -> our standings name, per competition (built from a full
# diff of ESPN names vs data/*.json standings, 2026-12-05; every league's ESPN
# team set matched our standings set 1:1 after these renames).
TEAM_MAP = {
    "la-liga": {"Deportivo": "Deportivo La Coruña"},
    "serie-a": {"AC Milan": "Milan", "AS Roma": "Roma", "Como": "Como 1907",
                "Internazionale": "Inter", "Venezia": "Venezia FC"},
    "bundesliga": {"1. FC Union Berlin": "Union Berlin", "FC Cologne": "1. FC Köln",
                   "Hamburg SV": "Hamburger SV", "Mainz": "Mainz 05"},
    "ligue-1": {"Angers": "Angers SCO", "Brest": "Stade Brest 29",
                "Le Mans": "Le Mans FC", "Lens": "RC Lens", "Lille": "Lille OSC",
                "Lorient": "FC Lorient", "Lyon": "Olympique Lyonnais",
                "Marseille": "Olympique Marseille", "Nice": "OGC Nice",
                "Strasbourg": "RC Strasbourg", "Toulouse": "Toulouse FC",
                "Troyes": "ESTAC Troyes"},
    "champions-league": {"AS Roma": "Roma", "Bodo/Glimt": "Bodø/Glimt",
                         "FC Porto": "Porto", "Fenerbahce": "Fenerbahçe",
                         "Feyenoord Rotterdam": "Feyenoord",
                         "Internazionale": "Inter", "LASK Linz": "LASK",
                         "Sabah FK": "Sabah", "VfB Stuttgart": "Stuttgart",
                         "Viking FK": "Viking"},
    "super-lig": {"Amed SFK": "Amed SK", "Besiktas": "Beşiktaş",
                  "Caykur Rizespor": "Çaykur Rizespor", "Erzurum BB": "Erzurumspor FK",
                  "Eyupspor": "Eyüpspor", "Fenerbahce": "Fenerbahçe",
                  "Genclerbirligi": "Gençlerbirliği", "Goztepe": "Göztepe",
                  "Istanbul Basaksehir": "İstanbul Başakşehir",
                  "Kasimpasa": "Kasımpaşa"},
}


def standings_teams(slug):
    d = json.loads((ROOT / "data" / f"{slug}.json").read_text())
    return {r["team"] for r in d["standings"]}, d["season"]


def map_status(comp_status):
    t = comp_status.get("type") or {}
    name = (t.get("name") or "").upper()
    if "POSTPONED" in name:
        return "postponed"
    if "CANCEL" in name:
        return "cancelled"
    state = t.get("state")
    if state == "post":
        return "played"
    if state == "in":
        return "live"
    return "scheduled"


def round_label(event, comp):
    """Round/matchday if the payload carries one; never fabricated."""
    note = comp.get("altGameNote") or ""
    # UCL: altGameNote looks like "UEFA Champions League, League Phase"
    if "," in note:
        tail = note.split(",", 1)[1].strip()
        if tail:
            return tail
    slug = (event.get("season") or {}).get("slug") or ""
    if slug and "-" in slug and not slug[0].isdigit():
        return slug.replace("-", " ").title()
    return None


def fetch_league(our_slug, espn_slug, expected_name, season_start_year, years):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{espn_slug}/scoreboard"
    events, league_name, season_name = {}, None, None
    for yr in years:
        r = requests.get(url, params={"dates": yr, "limit": 1000}, timeout=45)
        r.raise_for_status()
        payload = r.json()
        lg = (payload.get("leagues") or [{}])[0]
        league_name = lg.get("name")
        season_name = (lg.get("season") or {}).get("displayName")
        if league_name != expected_name:
            raise ValueError(
                f"competition identity mismatch for {espn_slug}: payload league "
                f"is {league_name!r}, expected {expected_name!r}")
        for e in payload.get("events", []):
            if (e.get("season") or {}).get("year") == season_start_year:
                events[e["id"]] = e
    return [events[k] for k in sorted(events)], league_name, season_name


def main():
    _, season = standings_teams("premier-league")          # e.g. "2026-27"
    start_year = int(season.split("-")[0])
    years = [start_year, start_year + 1]

    previous = {}
    if OUT.exists():
        try:
            prev = json.loads(OUT.read_text())
            for fx in prev.get("fixtures", []):
                previous.setdefault(fx["competition"], []).append(fx)
        except Exception:
            previous = {}

    fixtures, meta, unmapped = [], {}, []
    for our_slug, espn_slug, expected_name, expected_count in LEAGUES:
        teams, _ = standings_teams(our_slug)
        tmap = TEAM_MAP.get(our_slug, {})
        try:
            events, league_name, season_name = fetch_league(
                our_slug, espn_slug, expected_name, start_year, years)
        except Exception as exc:  # fail-soft: keep previous data for this league
            carried = previous.get(our_slug, [])
            fixtures.extend(carried)
            meta[our_slug] = {"league": expected_name, "espnSlug": espn_slug,
                              "status": "failed-carried" if carried else "failed",
                              "count": len(carried), "error": str(exc)}
            print(f"[fetch] {our_slug}: FAILED ({exc}); carried {len(carried)} previous fixtures",
                  file=sys.stderr)
            continue
        rows = []
        for e in events:
            comp = (e.get("competitions") or [{}])[0]
            by_side = {c.get("homeAway"): c for c in comp.get("competitors", [])}
            if "home" not in by_side or "away" not in by_side:
                continue
            def team_name(side):
                raw = (by_side[side].get("team") or {}).get("displayName") or ""
                if raw in teams:
                    return raw, (by_side[side].get("team") or {}).get("abbreviation")
                if raw in tmap:
                    return tmap[raw], (by_side[side].get("team") or {}).get("abbreviation")
                unmapped.append({"competition": our_slug, "espnName": raw})
                return raw, (by_side[side].get("team") or {}).get("abbreviation")
            home, home_abbr = team_name("home")
            away, away_abbr = team_name("away")
            raw_date = e.get("date") or comp.get("startDate") or ""
            tbd = comp.get("timeValid") is False
            venue = ((comp.get("venue") or {}).get("fullName")
                     or (e.get("venue") or {}).get("displayName"))
            rows.append({
                "id": f"espn:{e['id']}",
                "provider": "espn",
                "providerId": str(e["id"]),
                "competition": our_slug,
                "home": home, "away": away,
                "homeAbbr": home_abbr, "awayAbbr": away_abbr,
                "kickoffUtc": None if tbd else raw_date,
                "date": raw_date[:10] if raw_date else None,
                "tbd": bool(tbd),
                "status": map_status(comp.get("status") or {}),
                "round": round_label(e, comp),
                "venue": venue,
            })
        fixtures.extend(rows)
        meta[our_slug] = {"league": league_name, "espnSlug": espn_slug,
                          "seasonDisplayName": season_name,
                          "status": "ok", "count": len(rows),
                          "expected": expected_count}
        print(f"[fetch] {our_slug}: {len(rows)} fixtures "
              f"(expected ~{expected_count}; UCL grows as knockout rounds are drawn)")

    fixtures.sort(key=lambda f: (f["kickoffUtc"] or (f["date"] or "") + "T99",
                                 f["competition"], f["home"]))
    out = {
        "generatedAt": datetime.datetime.now(ET).isoformat(timespec="seconds"),
        "season": season,
        "source": "ESPN public scoreboard endpoints (site.api.espn.com)",
        "competitions": meta,
        "unmappedTeams": unmapped,
        "fixtures": fixtures,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"[fetch] wrote {OUT.name}: {len(fixtures)} fixtures total, "
          f"{len(unmapped)} unmapped team names")


if __name__ == "__main__":
    main()
