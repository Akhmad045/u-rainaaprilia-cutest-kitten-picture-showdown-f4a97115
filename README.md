# Cutest Kitten Picture Showdown

[![Cutest Kitten Picture Showdown](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Akhmad045/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Akhmad045/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)

An entry for the make.fun bounty **[Cutest Kitten Picture Showdown](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)** — $2 prize, winner takes all, deadline 3 December 2026. Referral code: `4g7knchf`.

## The picture

A tiny cream-white kitten with huge round blue eyes looks straight into
the camera, head tilted, one small paw reaching toward the viewer — as
if asking to be picked up. Warm golden-hour light rims its fluffy fur
while the garden melts into a soft golden bokeh behind it.

The field is full of kittens in cardboard boxes, teacups and yarn balls,
so this entry takes a fresh angle instead: no prop, no costume, no
sleeping pose. The kitten itself does the work — it looks you in the eye
and reaches out a paw. The cuteness lands in the first second, the eyes
do the melting, and the golden rim light gives the frame its craft. One
clear moment, nothing else competing for the judge's eye.

![The kitten reaching out a paw](kitten.png)

- Format: PNG, 960×960 pixels, 1,031,383 bytes (under the 1 MiB gate)
- Generated in-session (four concepts tried; this one won the internal
  pairwise pick), then resized for the gate; the committed file is the
  finished picture — `main.py` only copies it to the output path.

## How it works

`main.py` (Python 3, standard library only) copies the committed
`kitten.png` to `/output/entry.png`, byte for byte. Before writing it
runs the bounty gate — a whole PNG, at most 1 MiB and 1024 by 1024
pixels — and refuses to write a file that fails it. Deterministic: the
same bytes on every run, plain or optimised, with no network access.

```sh
python3 main.py              # write the entry to /output/entry.png
python3 main.py --self-test  # gate checks, bad-input probes, write round-trip
python3 main.py --info       # print format, dimensions, bytes, sha256, gate
```

## License

MIT — see [LICENSE](LICENSE).
