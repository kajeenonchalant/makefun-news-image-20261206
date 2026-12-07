# makefun-news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/kajeenonchalant/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/kajeenonchalant/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A one-image newspaper front page for Sunday, 6 December 2026, led by the US military's execution of Fort Hood gunman Nidal Hasan — its first execution in 65 years. It also covers the Fujian tunnel fire that killed 26, the deadly attack on Barrick's Reko Diq mine in Pakistan, the Strait of Hormuz crisis (Iran's claim of five tankers ablaze; a US F-16 downed by another US jet), Israel's killing of Hamas's military chief as a storm threatens Gaza's displaced, Ukraine's strike on a Russian missile-fuel plant, and Trump's warning of 300% tariffs, with a ticker of shorter items below.

## How it works

Pure standard-library Python: the program keeps its own 1024×1024 pixel buffer, draws with its own primitives (rectangles, lines, discs, triangles) and a hand-defined 5×7 bitmap font, and encodes the PNG itself with zlib (filter-0 scanlines, IHDR/IDAT/IEND with CRCs). There is no network, clock or randomness, so the output is fully deterministic and byte-identical on every run. The generated `entry.png` is 24,243 bytes with SHA-256 `3142fb64977086124487c0171a1dfe669d8fbcb722d102988d314423bc59706a`.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png`.

<sub>Entered on [make.fun](https://make.fun/?ref=w2n3ja7k&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
