# makefun-news-image-1128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/rinazco/makefun-news-image-1128/rank.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/rinazco/makefun-news-image-1128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

**World News in One Image — Saturday, 28 November 2026.** A single 1600×1500
PNG that sums up the day's world news, built for make.fun's
`news-image-20261128` bounty ($100).

![The entry image](entry.png)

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
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

`main.py` uses only the Python standard library and no network: it decodes
the shipped image asset (`news_image.b64`) and writes it to the output
directory as `entry.png`, byte-identical on every run.

## Rebuild the image

```sh
python3 generate_image.py news.json entry.png   # needs Pillow + DejaVu fonts
```

`news.json` holds the day's stories (headline, place, tag, summary);
`generate_image.py` renders the poster from it. The committed `entry.png`
is the exact output of that render, and `news_image.b64` is its base64 form.

## License

MIT — see `LICENSE`.
