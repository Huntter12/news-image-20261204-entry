# news-image-20261204 — "The World in One Day: Friday 4 December 2026"

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Huntter12/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Huntter12/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for the [make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204) ($100 in USDC).

A newspaper-front-page image summing up Friday 4 December 2026 as a
**day timeline: 32 verified stories, 12 regions, 13 drawn scenes**
(3 pictured leads + 10 pictured briefs; 19 text-only brief cards).

## The day

- **DAWN** — Kyiv mall hit on day three of Russian strikes; Nvidia's
  Jensen Huang grilled by the US Senate; WMO declares the strongest
  El Niño on record; bitcoin tumbles 14%.
- **MIDDAY** — Trump at the TSMC groundbreaking in Arizona; the Senate
  passes the Epstein files bill; gold and silver climb; Norway ousts
  the Nobel Peace Prize chair; the EU boards a 'shadow fleet' tanker.
- **EVENING** — Michael Caine dies at 93; a 'gnarly' storm floods
  California; Gaza floods; the Mercosur summit opens; Gambia votes
  tomorrow.

Every story is numbered 1–32 in timeline order across three colour
bands (amber / blue / violet), with a stats strip, a 12-region pin
map and a DATE CHECK footer. Every fact traces to a named source in
`stories.md`; nothing is invented.

## Files

- `build.py` — the renderer (stdlib + Pillow). Draws every scene in
  code (no AI images, no network at runtime). Deterministic: run it
  twice and `entry.png` is byte-identical. Every text block is
  measured and asserted to fit before it is drawn.
- `main.py` — entry point (stdlib only): copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR` (default `out/`).
- `entry.png` — the image, 1024×1024, ≤ 1 MiB.
- `stories.md` — the full verified story list with a named source per
  story, the stats-strip figures, region counts and the 13 drawn scenes.

## How to run / test

```bash
python3 build.py            # renders entry.png (asserts all text fits)
python3 main.py             # copies entry.png to $MAKEFUN_OUTPUT_DIR
# determinism: run build.py twice in separate dirs; md5 must match
python3 -c "import hashlib; print(hashlib.md5(open('entry.png','rb').read()).hexdigest())"
```

Requires Python 3 + Pillow to render. No network at runtime.
