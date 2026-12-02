# Cutest Kitten Picture Showdown

[![Cutest Kitten Picture Showdown](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Akhmad045/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Akhmad045/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)

This is an entry for the make.fun bounty **[Cutest Kitten Picture
Showdown](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)**.
One AI-generated kitten picture, judged pairwise; $2, winner takes all;
entries close 3 December 2026. Referral code: `4g7knchf`.

## The picture

A tiny cream-white kitten, barely bigger than a teacup, gazes straight
out of the frame with enormous round blue eyes. Its head is cocked to
one side and one small paw is stretched toward whoever is looking — as
if it wants to be picked up. Golden-hour sun catches the edges of its
fluffy fur while the garden behind it dissolves into warm, soft bokeh.

![The kitten reaching out a paw](kitten.png)

Four pictures were generated for this entry — a kitten hugging a mug of
cocoa in a knitted blanket, a kitten asleep in a pumpkin, a kitten with
a butterfly on its nose, and this one. This one won the internal
pairwise pick: the other three hide the kitten's eyes or bury the
kitten inside a prop, while this one puts the eyes and the outstretched
paw first, so the cuteness lands in the first second. The showdown's
field is flooded with kittens tucked into cardboard boxes, teacups and
balls of yarn; this entry does the opposite — no container, no costume,
no nap. The kitten reaches out of the picture toward the viewer, and
that single gesture carries the whole entry.

- Format: PNG, 960×960 pixels, 1,031,383 bytes — inside the 1 MiB gate
- The committed file is the finished picture. `main.py` only copies it
  to the output path, byte for byte.

## How it works

`main.py` runs on Python 3 with the standard library only. It reads the
committed `kitten.png`, checks the exact bytes against a pinned sha256,
runs the bounty gate (a whole PNG, at most 1 MiB, no side over 1024
pixels), and writes the picture to `/output/entry.png`. No network, no
third-party code, no randomness — the same bytes come out on every run.

```sh
python3 main.py              # write the entry to /output/entry.png
python3 main.py --self-test  # 14 checks: gate, hostile inputs, round-trip
python3 main.py --info       # format, dimensions, bytes, sha256, gate
```

## License

MIT — see [LICENSE](LICENSE).
