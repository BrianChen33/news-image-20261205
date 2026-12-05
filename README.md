# WORLD TODAY — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/BrianChen33/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/BrianChen33/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for [make.fun news-image-20261205](https://make.fun/bounty/news-image-20261205):
**"Sum up 5 December's world news in one image"** — one 1024×1024 image
summing up the day's world news, 11 stories, every item dated.

![WORLD TODAY — Saturday 5 December 2026](entry.png)

## The image

A one-page newspaper front: a full-width lead (Papua riots kill at least 62),
two supporting stories (India's central bank lifts its repo rate to 6%; a
blast kills five at Russia's nuclear-arms centre in Sarov), and eight dated
briefs — Lebanon, Kyiv, Congo, Kim's China visit, the Kennedy Center, TSMC
Arizona, Gaza, and Japan's first judicial recognition of an overseas
same-sex marriage. Every story prints its own true date (3 or 4 Dec); the
masthead dates the page Saturday 5 December 2026. All facts are in
[STORIES.md](STORIES.md) with sources.

Design: warm ivory paper, dark ink, one burgundy accent for dates and
illustration details; thin rules between brief rows, no boxed cards, so the
headlines carry the weight and the page stays legible at 300px.

## How it is built

- `render.py` (build-time only, Pillow) renders the image at 2048×2048 from
  the story data and downscales to 1024×1024 `entry.png`. All pictograms are
  drawn geometrically — no external images. System DejaVu fonts only. Every
  text line is measured against its box and the build fails loudly on
  overflow; nothing is silently clipped or shrunk.
- `main.py` (the graded entrypoint, Python standard library only) copies
  `entry.png` into the output directory (`MAKEFUN_OUTPUT_DIR`, else the
  script's directory, else `/output`) and validates it: PNG magic bytes,
  ≤ 1 MiB, dimensions ≤ 1024×1024. It prints the output path, bytes and
  SHA-256.

## Verify

```sh
python3 render.py   # renders entry.png (1024x1024, <= 1 MiB)
python3 main.py     # copies + validates entry.png, prints SHA-256
```
