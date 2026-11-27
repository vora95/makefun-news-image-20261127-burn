# THE DAY IN THE WORLD — news-image-20261127 (burn entry)

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/vora95/makefun-news-image-20261127-burn/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/vora95/makefun-news-image-20261127-burn/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A hero-led news briefing for Friday 27 November 2026: one big night scene
leads — the Russian drone strike on Kryvyi Rih — above five compact story
strips, so the image reads the way a real news homepage does: one dominant
story, then the rest of the world in brief.

## The six stories (all verified 27 Nov 2026 from Reuters / AP / BBC / NPR)

1. **UKRAINE** — Russian drones hit a mall and power grid in Kryvyi Rih;
   shopping centre struck, power and heating cut.
2. **THAILAND** — Bangchak Phra Khanong refinery blast in Bangkok;
   9 injured, all production units shut.
3. **HONG KONG** — One year on, mourners lay flowers for the 168 killed in
   the Tai Po (Wang Fuk Court) fire; towers still stand empty.
4. **NORTH KOREA** — Kim Jong Un inspects nuclear-material plants and vows
   more nuclear weapons after snubbing Trump's talks offer.
5. **UNITED STATES** — Thanksgiving coastal storm: 400+ flights cancelled,
   850,000 homes without power, Macy's parade pushed to Saturday.
6. **EGYPT** — Fuel tanker overturns on Cairo's Ring Road; 31 killed,
   21 injured, driver arrested.

## How it works

`main.py` (Python 3.13, PIL only, no network) draws the 1024×1024 image
deterministically and writes it to `/output/entry.png`. Two runs produce
byte-identical PNGs.

```
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
