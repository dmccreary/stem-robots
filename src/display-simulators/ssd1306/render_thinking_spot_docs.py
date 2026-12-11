#!/usr/bin/env python3
"""Make every OLED screen image in docs/kits/thinking-spot-bot/img.

Each image comes from running real code in the simulator: either one of
the kit's programs, or a sample program copied straight out of a lab page.
So when a program or a page changes, run this again and the pictures
follow.

    python3 render_thinking_spot_docs.py              # all images
    python3 render_thinking_spot_docs.py --out /tmp/x # somewhere else, to look first
"""

import argparse
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
KIT = REPO / "src" / "kits" / "thinking-spot-bot"
DOCS = REPO / "docs" / "kits" / "thinking-spot-bot"
sys.path.insert(0, str(HERE))
from ssd1306_sim import render, runner  # noqa: E402

# main.py always ends on its "Stopped" screen: the simulator presses Stop
# when the distance readings run out. So screen -2 is the one just before.
SHOTS = [
    # image, where the code comes from, distance readings (mm), which screen(s)
    ("standby.png", "main.py", [8190, 300], -2),
    ("main-screens.gif", "main.py", [8190, 300, 160, "ERR"], "all but the first"),
    ("tof-display-test.png", "tof-display-test.py", [190, 71, 120, 186], -2),
    ("hello-maker.png", ("06-display.md", 1), None, -1),
    ("distance-bar.png", ("06-display.md", 2), [220], -1),
    ("logo-hi.png", ("06-display.md", 3), None, -1),
]


def page_code(page, n):
    """The nth ```python block on a lab page, saved to a temporary file."""
    blocks = re.findall(r"```python\n(.*?)```", (DOCS / page).read_text(), re.S)
    tmp = Path(tempfile.mkdtemp()) / f"{Path(page).stem}-{n}.py"
    tmp.write_text(blocks[n - 1])
    return tmp


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DOCS / "img", help="where to save the images")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    runner.use_kit(KIT)
    for image, source, distances, which in SHOTS:
        program = page_code(*source) if isinstance(source, tuple) else source
        result = runner.run_program(program, distances=distances)
        screens = [data for _, data in result.screens()]
        frames = screens[1:] if which == "all but the first" else [screens[which]]
        render.save(frames, result.size, args.out / image, frame_ms=1200)
        label = f"{source[0]} block {source[1]}" if isinstance(source, tuple) else source
        print(f"wrote {args.out / image}  ({label}, {len(frames)} screen"
              f"{'s' if len(frames) > 1 else ''})")


if __name__ == "__main__":
    main()
