# ♥ FOOTY

♥ FOOTY — Cano's football fan page (repo: `footy`), published via GitHub Pages.
Brand mark: `assets/logo.svg` — a heart filled with the black-and-white soccer-ball pattern.

Live: https://canturkisci.github.io/footy/

Static page, same model as [canoreads](https://canturkisci.github.io/canoreads/):
`index.html` is the current page; prior versions will be archived under `versions/`.

Content (teams, leagues, fixtures, what-to-watch) is shaped by info Cano feeds in the ⚽ Footytube side chat.

## Daily refresh

Every day at 04:00 ET a scheduled job re-pulls all seven competitions
(standings, top scorers, top assists) as of that day, validates the data
(points = 3W+D, GD = GF-GA, played = W+D+L, total GF = total GA per table),
rebuilds `index.html` with `tools/build_page.py`, archives the day under
`versions/` (page + data snapshot; only `index.html` rolls forward), and pushes.
