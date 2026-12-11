#!/usr/bin/env python3
"""Render a kit program's SSD1306 OLED screens to a PNG or an animated GIF.

Runs the program in ordinary Python through the kit's own lib/ssd1306.py
driver (see README.md) and saves the screens it draws.

Examples (from this folder):

    # the last screen a program draws
    python3 render_lab.py --kit ../../kits/thinking-spot-bot \\
        display-thinking-spot-logo-64x64.py -o logo.png

    # feed the distance sensor some readings (mm); 'ERR' is a failed read.
    # List the screens it drew, then save the 3rd one.
    python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \\
        --distances 8190,300,160,300 --list
    python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \\
        --distances 8190,300,160,300 --screen 3 -o standby.png

    # every screen, as an animated GIF
    python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \\
        --distances 8190,300,160,300 --all -o main.gif
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ssd1306_sim import render, runner  # noqa: E402


def parse_distances(text):
    return [r if r.upper() == "ERR" else int(r) for r in text.split(",") if r]


def parse_color(text):
    parts = [int(p) for p in text.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("a color is R,G,B, like 255,255,255")
    return tuple(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("program", help="a program in the kit folder, or a path to a .py file")
    ap.add_argument("--kit", required=True, help="the kit folder (has config.py and lib/)")
    ap.add_argument("-o", "--output", help=".png for one screen, .gif for several")
    ap.add_argument("--distances", type=parse_distances,
                    help="distance sensor readings in mm, e.g. 8190,300,ERR,160")
    ap.add_argument("--no-sensor", action="store_true",
                    help="the distance sensor is unplugged")
    ap.add_argument("--screen", type=int, action="append",
                    help="save the Nth screen the program drew (1 = first, "
                         "-1 = last). Repeat it for a GIF.")
    ap.add_argument("--at", type=float, action="append",
                    help="save the screen showing at this many ms of fake time. "
                         "Repeat it for a GIF.")
    ap.add_argument("--all", action="store_true", help="save every screen (GIF)")
    ap.add_argument("--list", action="store_true", help="list the screens and stop")
    ap.add_argument("--limit", type=float, default=120_000,
                    help="stop the program after this many ms of fake time")
    ap.add_argument("--scale", type=int, default=4, help="pixels per OLED pixel")
    ap.add_argument("--fg", type=parse_color, default=render.WHITE,
                    help="lit pixel color as R,G,B (default white)")
    ap.add_argument("--plain", action="store_true", help="no bezel around the screen")
    ap.add_argument("--frame-ms", type=int, default=900, help="GIF time per screen")
    ap.add_argument("--echo", action="store_true", help="show what the program prints")
    args = ap.parse_args()

    runner.use_kit(args.kit)
    result = runner.run_program(args.program, distances=args.distances,
                                limit_ms=args.limit, sensor_missing=args.no_sensor,
                                echo=args.echo)
    screens = result.screens()
    if not screens:
        sys.exit(f"{args.program} never drew a screen ({result.ended}).")

    if args.list or not args.output:
        print(f"{args.program}: {len(screens)} screens, ended by {result.ended}")
        for n, (ms, data) in enumerate(screens, 1):
            lit = sum(bin(b).count("1") for b in data)
            print(f"  screen {n:3d}  at {ms:9.1f} ms  {lit:5d} pixels lit")
        if not args.output:
            print("Add -o FILE to save an image.")
        return

    if args.all:
        frames = [data for _, data in screens]
    elif args.at:
        frames = [result.at(ms) for ms in args.at]
        if None in frames:
            sys.exit("Nothing was on the screen yet at one of those --at times.")
    elif args.screen:
        try:
            frames = [screens[n - 1 if n > 0 else n][1] for n in args.screen]
        except IndexError:
            sys.exit(f"There are only {len(screens)} screens (see --list).")
    else:
        frames = [screens[-1][1]]

    path = render.save(frames, result.size, args.output, frame_ms=args.frame_ms,
                       scale=args.scale, fg=args.fg, plain=args.plain)
    print(f"wrote {path} ({len(frames)} screen{'s' if len(frames) > 1 else ''})")


if __name__ == "__main__":
    main()
