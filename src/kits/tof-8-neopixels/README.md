# Time-of-Flight NeoPixel Kit

A Raspberry Pi Pico on a breadboard with a VL53L0X time-of-flight distance
sensor, a strip of 8 NeoPixels, and two push buttons. Students hold a hand
over the sensor and watch the strip show how far away it is. The lessons
start with blinking one LED and end with eight different ways to show
distance with light. Along the way students learn I2C, sensor calibration,
non-linear scales, and button-driven modes.

This is a standalone kit (no chassis or motors), so its name has no `-bot`
suffix.

## Wiring

### VL53L0X distance sensor (I2C bus 0)

| Sensor pin | Pico pin | Notes |
|---|---|---|
| VIN | 3V3 OUT (pin 36) | 3.3 V from the Pico's own regulator |
| GND | GND (pin 38) | Any GND pin works |
| SDA | GP12 (pin 16) | I2C0 data |
| SCL | GP13 (pin 17) | I2C0 clock |

The RP2040 chip only lets I2C bus 0 use GP12 as SDA and GP13 as SCL, not
the other way around. If the two wires are swapped, `02-probe.py` notices
and tells you which wire to move. No extra pull-up resistors are needed:
the sensor board has its own.

### NeoPixel strip

| Strip wire | Pico pin | Notes |
|---|---|---|
| DIN (data in) | GP0 (pin 1) | Pixel 0 is the pixel closest to DIN |
| GND | GND (pin 3) | |
| +5V | VBUS (pin 40) | 5 V straight from the USB cable |

The strip runs on VBUS so its current comes straight from USB and doesn't
load the Pico's 3.3 V regulator, which powers the sensor. All the programs
also run the pixels at half power or less, so the strip never draws more
than USB can supply.

### Mode buttons

| Button | Pico pin | Other leg |
|---|---|---|
| NEXT | GP14 (pin 19) | GND |
| PREVIOUS | GP15 (pin 20) | GND |

The programs turn on the Pico's internal pull-up resistors, so each pin
reads 1 while its button is up and 0 while it's pressed. If the buttons
work backwards from how they sit on your breadboard, swap the two numbers
in `config.py`.

## Files

| File | Purpose |
|---|---|
| `01-blink-on-board-led.py` | Blinks the Pico's own LED. Proves the computer can send programs to the Pico. No wiring needed. |
| `02-probe.py` | Wiring check for the distance sensor. Checks the I2C wires' resting levels, scans GP12/GP13 for devices, scans again with the wires swapped, reads the chip ID (a VL53L0X answers `0xEE`), and takes one reading. If the wrong sensor is plugged in, it names the likely chip. |
| `03-buttons-test.py` | Prints each button press and lights the Pico's LED while a button is held down. Teaches pull-up resistors. |
| `04-blink-neopixel-test.py` | Blinks `strip[0]` red every half second. The first NeoPixel program: set a color, then `write()`. |
| `05-color-test.py` | Lights pixels 0 to 7 one at a time in rainbow colors, then slides the rainbow along the strip, so every pixel shows every color. Finds a dead pixel. |
| `06-tof-test.py` | Prints raw distance readings in millimeters. In Thonny, View > Plotter turns them into a graph. |
| `07-calibrate-tof-sensor.py` | The student lowers a finger onto the sensor while a blue bar fills. The smallest reading becomes the sensor's zero point, saved in `calibration.json` on the Pico. |
| `08-display-dist-test.py` | Shows distance as one green pixel on a square-root scale (small steps near the sensor, big steps far away). A red pixel 7 means nothing is in range. Uses the saved zero point. |
| `09-mode.py` | Eight display modes. NEXT and PREVIOUS change the mode, and a white pixel shows the mode number. Modes: moving dot, color change, rainbow glow, heat map, closing gap, scanner, sparkle, heartbeat. |
| `10-demo.py` | Runs all eight modes by itself, about 5 seconds each. |
| `11-table-display.py` | A calm table display. A dim, slowly breathing rainbow (plus a "wave here" sweep every 20 seconds) until a hand comes within 50 cm, then one of the eight modes, with each new visitor getting the next one. It goes back to waiting after 10 seconds with no hand. Hold either button for 2 seconds to switch quiet mode, which shows one dim pixel while waiting. One steady red pixel at power-up means the sensor wasn't found. To run it at power-up: `mpremote cp 11-table-display.py :main.py`. |
| `main.py` | Runs by itself at power-up. Its one line, `exec(open("10-demo.py").read())`, starts the Lab 10 demo, so the demo's code has only one copy. |
| `config.py` | Every pin number and setting in one place. |
| `lib/VL53L0X.py` | The distance sensor driver (the same one the Thinking Spot Robot uses). |
| `upload-code.sh` | Uploads `lib/`, `config.py`, every numbered program, and `main.py` last. It never overwrites `calibration.json`. |

`09-mode.py`, `10-demo.py` and `11-table-display.py` each carry their own copy of the
eight mode functions, so each one runs on its own. If you change a mode in
one, copy the change into the others.

## Uploading

```bash
./upload-code.sh
```

The script finds the Pico's port by itself. To pick one:
`PORT=/dev/cu.usbmodem14401 ./upload-code.sh`. Quit Thonny first, because
only one program can use the port at a time.

Then run any program from Thonny (open it, press F5), or from a terminal:

```bash
mpremote run 02-probe.py
```

`upload-code.sh` also installs `main.py`, which starts the Lab 10 demo
whenever the Pico gets power. To run the calmer table display at
power-up instead:

```bash
mpremote cp 11-table-display.py :main.py
```

Run `./upload-code.sh` again to put the demo back.

## For Instructors, Mentors, and Volunteers

- **Estimated time:** about two hours for lessons 01 to 08, usually split
  across two sessions, plus 45 to 60 minutes for 09 and 10, which work well
  as open-ended time for inventing new modes. The
  [instructor guide](../../../docs/kits/tof-8-neopixels/instructor-guide.md)
  has a session-by-session plan.
- **Before class:** flash MicroPython onto every Pico and run
  `./upload-code.sh` once per board. Then run `07-calibrate-tof-sensor.py`
  on each board, or have students do it as a lesson.
- **Common failure: the wrong sensor on the breadboard.** Many sensors look
  alike: small purple or blue boards with four pins. When this kit was first
  built, the board on GP12/GP13 was an SHT40 temperature sensor from another
  kit. `02-probe.py` found a device at `0x44` instead of `0x29` and named it
  as a likely SHT40. If the probe names another chip, check the label on the
  sensor before you check the wires.
- **Old programs on a reused Pico.** A Pico from another kit may still have
  a `main.py` that starts at power-up and drives the pins. Run
  `mpremote fs ls` and delete leftover files before uploading this kit.
- **Running it on a display table:** the demo in `main.py` never stops
  changing. For a long day beside volunteers, install `11-table-display.py`
  as `main.py` (see Uploading). Lay the kit sensor-up. Anything more
  than 50 cm away (like the ceiling) counts as nobody there, so only a hand
  over the table wakes it. If the waiting rainbow bothers the people
  sitting next to it, hold either button for 2 seconds: quiet mode leaves
  one dim blue pixel on and still plays for every visitor. Quiet mode
  turns off again when the Pico restarts.
- **If a student gets stuck:** run `02-probe.py` and read every line. It
  checks the sensor wiring step by step and says what to fix.
- **Pixels light in the wrong place:** pixel 0 is the end where DIN comes
  in. If 08 shows "touching" at the far end of the strip, the strip is just
  facing the other way on the breadboard.
