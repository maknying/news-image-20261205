# The World in One Page, 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/maknying/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/maknying/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A newspaper front page that sums up Saturday 5 December 2026 in a single
1024×1024 image: one lead story, then 44 more stories in four columns under
the sections USA, Russia & Ukraine, China, Indonesia, Europe, Middle East
and Rest of the World — 45 verified stories in total.

The lead is the deadly unrest in Indonesia's Papua region, where police said
at least 62 people were killed. Other stories include Trump's $265bn TSMC
groundbreaking in Arizona, Nvidia's chief being grilled in the Senate, the
Epstein files bill reaching the president's desk, Ukraine's strike on
Russia's Sverdlov explosives plant, Kim Jong Un's state visit to China, and
three oil tankers hitting mines in the Strait of Hormuz. Every fact was
checked against its original reporting (Reuters, AP, AFP, BBC and others);
the full source list is in `SOURCES.md`.

## How it works

- `render.py` draws the page with Pillow (needed only to render it once,
  locally) and writes `entry.png`. It is kept in the repo for provenance.
- `main.py` is the graded program. It uses the Python 3 standard library
  only: it copies the pre-rendered `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `./out/entry.png` when unset) and
  verifies the copy's sha256, dimensions (1024×1024) and size (< 1 MiB).
  Nothing is drawn at run time, so two runs write identical bytes.

## Run it

```sh
python3 render.py   # renders entry.png (needs Pillow)
python3 main.py     # writes out/entry.png and verifies it
```

## License

MIT — see `LICENSE`.
