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
bands (amber / blue / violet), with a stats strip, a DAY IN NUMBERS
strip and a DATE CHECK footer. Every fact traces to a named source in
`stories.md`; nothing is invented.

## v2 (branch `v2`)

v1 scored judge 953,989 (rank 1,382/2,661, gap −28,461 to the #50 bar)
because its drawn scenes were too simple — several pictured cards were
near-empty colour bars and the pin map was a plain ellipse. v2 applies
the geometry the sibling news-image-20261203 series proved scores
~981–984: 138px lead cards with 66px lead scenes, equal-weight 55px
pictured-brief scenes (no thumbnails, no flat-bar scenes), widow-free
headlines by measurement, and a DAY IN NUMBERS strip in place of the
pin map. Same 32 verified stories, facts verbatim; only geometry, card
furniture, headline fitting and scene drawings changed. The TSMC
groundbreaking is now a real construction scene (fab skeleton, tower
crane, dirt mound) instead of a blue bar with "AI".

## Files

- `build.py` — the renderer (stdlib + Pillow). Draws every scene in
  code (no AI images, no network at runtime). Deterministic: run it
  three times in separate dirs and `entry.png` is byte-identical
  (md5 `b38f2fd3d86346063b99fbe4139b1c8d`). Every text block is
  measured and asserted to fit before it is drawn.
- `main.py` — entry point (stdlib only): verifies `entry.png` is a
  PNG and delivers it in place, reporting size and md5.
- `entry.png` — the image, 1024×1024, ≤ 1 MiB.
- `stories.md` — the full verified story list with a named source per
  story, the stats-strip figures, region counts and the 13 drawn scenes.

## How to run / test

```bash
python3 build.py            # renders entry.png (asserts all text fits)
python3 main.py             # delivers entry.png in place, prints md5
# determinism: run build.py in three separate dirs; md5 must match
python3 -c "import hashlib; print(hashlib.md5(open('entry.png','rb').read()).hexdigest())"
```

Requires Python 3 + Pillow to render. No network at runtime.
