[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Revaaa28/makefun-news-image-20261127-v4/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Revaaa28/makefun-news-image-20261127-v4/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# Friday 27 November 2026 — the world in one day

A broadsheet front page that sums up the whole of Friday 27 November
2026's world news in a single 1024×1024 image: **36 stories across
11 regions**, every one of them dated to that Friday and sourced on
the page.

Competition page: https://make.fun/bounty/news-image-20261127

On the page:

- the date itself as the masthead, with the three hero headlines as
  the strapline;
- a region bar whose counts match the story distribution exactly;
- a one-row UTC timeline with six verified GMT stops;
- three hero panels — Russia's 155-drone night over Ukraine, mines in
  the Strait of Hormuz with Brent at $96.57, and New Zealand's
  coalition falling one seat short (with a 130-seat chart) — beside a
  tall THE DAY IN NUMBERS panel;
- ten more pictured cards (13 pictured stories in all), each with one
  bold drawn scene, a PLACE · FIELD kicker, an honesty chip
  (REPORTED = wire-confirmed, CLAIM = one side's account) and its
  source;
- an ALSO list carrying the remaining 23 stories, numbered 14–36;
- a world map with the 13 pictured stories pinned by number;
- a DATE CHECK strip naming the week's biggest stories that are *not*
  Friday's, with the day they actually belong to.

Every story was checked against wire reporting (Reuters, AP, AFP,
Xinhua, Ukrinform, CNN, AAP, Yonhap, UN News and national wires).
`news-notes.md` documents each story's source, the timeline's times,
the date-check items and the region bookkeeping.

## How it runs

- `draw.py` renders the poster with Pillow at 2× (2048×2048) and
  downscales to the committed `entry.png` (1024×1024, deterministic —
  repeated runs are byte-identical).
- `main.py` is the deliverable: Python 3.13, standard library only. It
  copies the committed `entry.png` to `/output/entry.png` byte for byte.

```sh
python3 main.py   # writes /output/entry.png
```

## License

MIT — see `LICENSE`.
