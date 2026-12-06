# Saturday 5 December 2026 — The World in One Day

A make.fun news-image entry: the whole day's world news on one
1024×1024 front page, drawn entirely in code (Pillow + bundled DejaVu
fonts, no photos, no network at render time).

**v2 (night-press edition, current): 34 verified stories** — every one
first reported on Saturday 5 December 2026: 3 lead cards + 10 more
cards + 21 one-liners. **11 regions, 24 fields, 13 drawn scenes**
(each illustration carries a fact: the scales of justice, the mine pit,
the F1 car, the tunnel fire, the Bitcoin plunge, the F-16 over the
Strait, the dark grid, the ballot box, the Doha dome, the 40°C sun,
the Falcon 9, the World Cup pitch, the grounded jet). UTC timeline,
6-figure big-number strip, numbered world map with pins + leader lines,
DATE CHECK box naming the excluded stories with their dates, and a
"WHY IT MATTERS" box under every lead.

## Leads (v2 — all confirmed evening results)

1. **Firing squad ends a 65-year wait** — Nidal Hasan, 56, executed at
   1:17 p.m. CST at Fort Hood; first US military execution since 1961
   (US Army / Reuters).
2. **Reko Diq siege ends: 8 dead, 1,000+ freed** — SSG commandos end
   the night-long siege; all 7 gunmen killed; the dead are 1 Australian,
   2 South Africans, 5 Pakistanis, plus 1 soldier (ISPR / Reuters).
3. **Hadjar storms to a maiden pole** — Isack Hadjar, 22, takes his
   first F1 pole in 1:23.956, 0.117s clear of champion Antonelli
   (formula1.com / FIA).

## Build

```sh
python3 render.py   # renders entry.png (1024x1024, deterministic)
python3 main.py     # validates the PNG and copies it to /output/entry.png
```

`main.py` is standard library only, so it runs where Pillow is not
installed; `render.py` needs Pillow and the bundled `fonts/`.

## Files

- `render.py` — the v2 renderer (night-press palette; layout, scenes,
  map, all in code)
- `render_v1.py` — the v1 renderer (cream-paper edition, 41 stories),
  kept for reference
- `main.py` — stdlib PNG validator + copy to `/output/entry.png`
- `entry.png` — the front page (1024×1024)
- `fonts/` — DejaVu Sans / DejaVu Serif (regular + bold), bundled so the
  render is identical everywhere
- `BUILD-REPORT.md` — counts, sources, verification notes, pending items
