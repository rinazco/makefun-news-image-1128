# makefun-news-image-1128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/rinazco/makefun-news-image-1128/rank.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/rinazco/makefun-news-image-1128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

**World News in One Image — Saturday, 28 November 2026.** A single 1600×1500
PNG that sums up the day's world news, built for make.fun's
`news-image-20261128` bounty ($100).

## What's in the image

Six real stories reported on 28 November 2026 (Reuters news schedule and
The Hear's global news archive for that day):

- **Lead — Jerusalem:** at risk of losing power, Netanyahu offers a unity
  government in which rival Gadi Eisenkot would serve as prime minister first.
- **Gulf of Oman:** US forces disable a Palau-flagged ship accused of running
  the Iran blockade.
- **Ukraine:** a 162-drone overnight barrage hits Dnipro, Bila Tserkva and
  Kremenchuk; seven dead in Nizhyn.
- **Southern California:** a magnitude-5.0 quake off Manhattan Beach shatters
  glass at LAX and forces a Delta jet to abort landing.
- **United States:** Black Friday online spending jumps 11% to a record
  $13.1 billion (Adobe Analytics).
- **Manchester:** Brentford thrash Manchester United 4-0, two goals from
  Callum Wilson, on Mauricio Pochettino's home debut.

## Run it

```sh
node main.ts               # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

`main.ts` uses only the Node standard library and no network. There is no
image asset in this repository: the program **draws the poster itself at
runtime** — a hand-defined 5×7 bitmap font, a measured panel layout and a
minimal PNG encoder are all in `main.ts`, and the day's stories are
TypeScript literals in the same file. The output is byte-identical on
every run.

## License

MIT — see `LICENSE`.
