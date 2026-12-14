# loaf-achieved

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/a5044673838-gif/loaf-achieved/rank.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/a5044673838-gif/loaf-achieved/reward.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot has clearly lost its fight with a bag of
flour — face and apron dusted white, a burst flour sack slumped on the
counter beside it — and could not care less. Both arms hoist a wooden
board overhead, and on it sits its first sourdough: enormous, golden,
scored across the crown, and leaning so hard to the right that the heavy
end sags over the board's edge like it might slide off at any second.

The joke lands in one glance because everything points at the contrast:
one glowing eye wide with wonder, the other squinting with pure pride,
a small triumphant smile, and a loaf that is technically bread and
emotionally a landslide. The warm, uncluttered kitchen — morning window,
a shelf of jars, one hanging ladle — keeps the hopeful face and the
sagging loaf centre stage.

The picture is drawn entirely by `main.py`: a pure Python 3 standard
library program that hand-rasterises the scene with 2x supersampling
(ellipses, rotated ellipses, capsules, polygons, alpha-blended flour
dust) and encodes the PNG itself via `zlib`/`struct`. No image assets,
no third-party packages, and byte-identical output on every run.

Competition: https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7

## Run it

```bash
python3 main.py
```

This writes `/output/entry.png` (creating `/output` if needed): a single
1024x1024 PNG, well under 1 MiB.
