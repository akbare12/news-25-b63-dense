# The World Today — Dense Front Page

[![News bounty](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![Rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b63-dense/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![Reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b63-dense/reward.svg)](https://make.fun/bounty/news-image-20261125)

A dense one-page newspaper front page for **Wednesday, 25 November 2026**:
**50 stories across 10 regions**, each card carrying its own mini-scene,
story number, region mark and a literal **C** (confirmed), **R** (reported)
or **CL** (claim) badge.

## Top stories

1. **Trump hits 14 partners with new tariffs; China at 20%** — Washington
   widens duties on imports as trade partners weigh their replies.
2. **Kospi crashes 6.16% to 4,697.51 in chip selloff** — Samsung falls 9.87%
   and SK Hynix 11.05% as AI fears grip Seoul.
3. **Shenzhou-24 docks at Tiangong with first foreign astronaut** —
   Pakistan's Muhammad Zeeshan Ali joins the station crew in a historic
   first.

Also inside: the Bogor mine collapse (9 dead, 17 trapped) and the COP31
climate talks opening with finance first.

## Regions

North America, East Asia, Southeast Asia, Europe, South Asia, Middle East,
Africa, Latin America, Oceania, Global — 5 stories each.

## Reading the marks

Every card shows a number badge (story order, 1–50), a region code and a
status letter: **C = confirmed**, **R = reported**, **CL = claim**. The
same legend is printed in the footer of the page.

## How it is built

- `gen.py` renders `entry.png` (1024 x 1024) at build time with Pillow.
- `main.py` is stdlib-only: it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`, nothing else.

Run the render with `python3 gen.py`, then `python3 main.py`.
