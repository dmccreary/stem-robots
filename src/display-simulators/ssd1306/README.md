# SSD1306 Display Simulator

A desktop simulator for the **128×64 SSD1306 OLED** displays on this
repo's robots. It runs a kit's real MicroPython programs in ordinary
Python, through the kit's own `lib/ssd1306.py` driver, and captures every
screen the driver sends. Use it to:

- **make documentation images**: a PNG of any screen, or an animated GIF
- **check programs without a robot**: every lab page's sample code can be
  run on fake hardware to catch errors before class

It is modeled on the GC9B72 round-display simulator in the
clocks-and-watches project, and on the robot-faces book's OLED renderer.
Unlike that renderer, it is **pixel-exact**: `framebuf` here is a
line-by-line copy of MicroPython's own drawing code, and text uses
MicroPython's real 8×8 font, taken from a board or a firmware file. `checks/check_against_robot.py`
proves it by redrawing six screens read back from a real robot and
comparing every byte.

It lives outside the kit folders on purpose: `upload-code.sh` only copies
files from inside a kit folder, so none of this ever lands on a Pico.

## Requirements

Python 3.9 or newer and [Pillow](https://pypi.org/project/pillow/)
(`pip install pillow`). No MicroPython and no board.

MicroPython's font is compiled into its firmware, so `dump_font.py` needs
one of two sources: a Pico plugged in with Thonny closed, or the `.uf2`
firmware file you flash a Pico with. The current `ssd1306_sim/font.py`
came from `RPI_PICO-20260824-v1.29.0.uf2`, the firmware on the Thinking
Spot Bot.

## Quick start

From this folder:

```bash
# Only if ssd1306_sim/font.py is missing: get MicroPython's 8x8 font,
# from a firmware file or from a connected Pico (Thonny closed)
python3 dump_font.py --uf2 ~/Downloads/RPI_PICO-20260824-v1.29.0.uf2
python3 dump_font.py

# Prove the simulator matches a real robot's screen, byte for byte
python3 checks/check_against_robot.py

# Regenerate every screen image in docs/kits/thinking-spot-bot/img
python3 render_thinking_spot_docs.py
```

## Rendering one program: `render_lab.py`

Works on any kit folder with a `config.py` and a `lib/ssd1306.py`.

```bash
# the last screen a program draws
python3 render_lab.py --kit ../../kits/thinking-spot-bot \
    display-thinking-spot-logo-64x64.py -o logo.png

# give the distance sensor some readings, list the screens, save one
python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \
    --distances 8190,300,160,ERR --list
python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \
    --distances 8190,300,160,ERR --screen 4 -o standby.png

# every screen as an animated GIF
python3 render_lab.py --kit ../../kits/thinking-spot-bot main.py \
    --distances 8190,300,160,ERR --all -o main.gif
```

| Option | Meaning |
|---|---|
| `--distances MM,MM,...` | Readings for the fake distance sensor, in order. `ERR` makes that read fail. When they run out, the simulator presses **Stop** (a `KeyboardInterrupt`), so the program's own cleanup code runs. Without this option, the sensor sees nothing (8190 mm) forever. |
| `--no-sensor` | The distance sensor is unplugged: creating it fails. |
| `--screen N` | Save the Nth screen the program drew (1 is the first, -1 the last). Repeat for a GIF. |
| `--at MS` | Save the screen showing at this many milliseconds of fake time. Repeat for a GIF. |
| `--all` | Save every screen, as a GIF. |
| `--list` | List the screens with their times, and stop. |
| `--limit MS` | Stop the program after this much fake time (default 120000). |
| `-o FILE` | `.png` for one screen, `.gif` for several (`--frame-ms` per screen). |
| `--fg R,G,B` | Lit pixel color (default white). |
| `--plain` | No bezel around the screen. |
| `--echo` | Show what the program prints. |

## How it works

`ssd1306_sim/hardware.py` puts fake modules into `sys.modules` before the
program runs:

| Module | What the fake does |
|---|---|
| `machine` | `Pin`, `PWM`, `I2C`, `SPI`, `Timer`, `ADC`. An `SPI.write()` longer than one byte is a whole screen from the driver, so it is saved as a frame. |
| `utime` / `time` | A fake clock: `sleep()` moves it forward instead of waiting. A screen takes 2.5 ms to send and a sensor reading 33 ms, so busy loops still move the clock. |
| `framebuf` | `ssd1306_sim/framebuf.py`, the pixel-exact copy |
| `neopixel` | MicroPython's built-in `NeoPixel` class; `write()` is recorded |
| `VL53L0X` | A fake distance sensor that hands out `--distances` |
| `micropython`, `ustruct`, `ubinascii`, `urandom`, `ujson` | `const()` and the matching Python modules |

The kit's own `lib/ssd1306.py` is **not** faked. It runs unchanged and
sends its buffer over the fake SPI bus, so each frame is exactly the
1,024 bytes a Pico would send. `random` is seeded, so the robot's random
turns come out the same on every run.

## Limits

- Only 1-bit `MONO_VLSB`, `MONO_HLSB`, and `MONO_HMSB` framebuffers.
  `ellipse()` and `poly()` raise `NotImplementedError`.
- The program must be valid Python 3.
- `ssd1306_sim/font.py` is made by `dump_font.py`; without it, `text()`
  stops with a message telling you to run it.
