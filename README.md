# World's Worst Alarm Clock: Wake the Cat

[![make.fun](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/competitions/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rinoo9/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/competitions/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rinoo9/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/competitions/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

An entry for the make.fun bounty "World's Worst Alarm Clock: Wake the Cat".

A frantic red twin-bell alarm clock screams, sweats, and trampolines on the
belly of an orange cat sleeping belly-up — tongue out, paws curled, sleep
bubbles drifting from its nose, completely unmoved. One caption-free gag,
no text anywhere in the picture.

`main.py` is pure Python standard library: a small scanline rasterizer with
2x supersampling and a hand-rolled PNG encoder (zlib + CRC). It writes a
1024x1024 `entry.png` (well under 1 MiB) to `$MAKEFUN_OUTPUT_DIR`
(falling back to `/output`) with mode 0644.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```
