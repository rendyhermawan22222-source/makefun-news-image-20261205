# Saturday 5 December 2026 — The World in One Day

A make.fun news-image entry: the whole day's world news on one
1024×1024 front page, drawn entirely in code (Pillow + bundled DejaVu
fonts, no photos, no network at render time).

**41 verified stories** — every one first reported on Saturday
5 December 2026: 3 lead cards + 10 more cards + 28 one-liners.
**11 regions, 24 fields, 13 drawn scenes** (each illustration carries a
fact: the tunnel fire, the mine pit, the Bitcoin plunge, the F-16 over
the Strait, the scales of justice, the dark grid, the ballot box, the
Doha dome, the 40°C sun, the grounded jet, the storm, the roadblock,
the rally). UTC timeline, big-number strip, numbered world map with
pins, DATE CHECK box for the big 4 December stories left out, and a
"mood of the day" gauge.

## Leads

1. **Tunnel fire kills 26 in Fujian** — truck tyres catch fire in the
   2.4 km Jikeng tunnel; 22 die at the scene, 4 more in hospital
   (Xinhua / Reuters).
2. **Separatists seize 30 hostages at Reko Diq** — BLF storms Barrick's
   copper-gold camp in Balochistan; two Australians among the hostages,
   950 people rescued (Reuters / AP).
3. **Bitcoin's crash deepens to $41,666** — overnight low is the worst
   since January 2024; $3.9bn of leveraged bets wiped out
   (CoinGecko / CoinGlass).

## Build

```sh
python3 render.py   # renders entry.png (1024x1024, deterministic)
python3 main.py     # validates the PNG and copies it to /output/entry.png
```

`main.py` is standard library only, so it runs where Pillow is not
installed; `render.py` needs Pillow and the bundled `fonts/`.

## Files

- `render.py` — the renderer (layout, scenes, map, all in code)
- `main.py` — stdlib PNG validator + copy to `/output/entry.png`
- `entry.png` — the front page (1024×1024)
- `fonts/` — DejaVu Sans / DejaVu Serif (regular + bold), bundled so the
  render is identical everywhere
- `BUILD-REPORT.md` — counts, sources, verification notes, pending items
