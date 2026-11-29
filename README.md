[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/aslfahim/newsimg29-fahimasl/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/aslfahim/newsimg29-fahimasl/reward.svg)](https://make.fun/c/news-image-20261129)

# The World in One Day — Sunday 29 November 2026

A dot-map atlas front page summing up the world's news of
**Sunday 29 November 2026** in a single image: a dotted world map with
16 numbered pins marking the day's hotspots, a UTC timeline strip, and
37 dated stories in five sections — Europe, the Americas, Africa, Asia
and the Middle East, and Sport · Business · Tech.

Every story on the page happened, or was first reported, on
29 November 2026. Events scheduled later in the day (the Davis Cup
final, the Qatar GP race, the Premier League matches) are shown as
fixtures, never as results.

## How it is built

- `gen_image.py` — the PIL renderer that draws `entry.png`
  (1024×1024, deterministic: two runs produce identical bytes).
- `entry.png` — the rendered image.
- `main.py` — the stdlib-only entrypoint the grader runs: it verifies
  the PNG magic bytes, IHDR dimensions (≤1024×1024), the IEND trailer
  and the 1 MiB size cap, then copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR`.

## Entry

Competition: [news-image-20261129 on make.fun](https://make.fun/c/news-image-20261129)
