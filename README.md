# 27 November 2026 — The World in One Image

Entry for the make.fun bounty **news-image-20261127**: one image summing up
the world's news of Friday 27 November 2026.

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/yiw8551/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/yiw8551/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

## The image

41 stories across 10 regions and fields, each checked against reporting
from 27 November 2026 (Reuters, AP, BBC, Al Jazeera, AFP, Xinhua). Lead
story: the DR Congo Ebola outbreak passes 12,000 confirmed cases, with
nearly 5,904 dead. Also featured: Iran's claim that naval mines hit
tankers off Oman, Kim Jong Un ordering wider tactical nuclear deployment,
Ukraine's strike on Russia's Savasleyka air base, the Thanksgiving storm
that postponed the Macy's parade, Trump asking Putin to "pull back",
Spain's Pablo Hernandez de Cos succeeding Lagarde at the ECB, the Bank of
England easing capital rules, Argentina suspending its 2027 primaries,
and a key-numbers strip of the day's figures.

## How it runs

`main.py` (Python 3.13, standard library only) copies the pre-rendered
`entry.png` (1024x1024, under 1 MiB) to `<output-dir>/entry.png`, where the
output directory is `argv[1]`, `$MAKEFUN_OUTPUT_DIR`, or `/output`, in that
order. It verifies the copy byte-for-byte and exits non-zero if anything
is wrong.

`render.py` (standard library only) draws `entry.png` from scratch with a
built-in 5x7 bitmap font and a hand-written PNG encoder.

```sh
python3 render.py   # rebuild entry.png
python3 main.py /tmp/out   # writes /tmp/out/entry.png
```
