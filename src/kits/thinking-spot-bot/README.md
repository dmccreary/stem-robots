# Thinking Spot Robot

A Cytron Maker Pi RP2040 robot that drives around without bumping into
things. A VL53L0X time-of-flight sensor measures the distance to whatever is
in front of it, and a 128x64 SSD1306 OLED display shows The Thinking Spot
logo and what the robot is doing. The board's two NeoPixels and its speaker
show the robot's status too, so you can follow along without a screen or a
computer.

At power-up the robot waits in standby. Hold your hand closer than 10 cm to
the sensor and it starts driving. When something gets closer than 12 cm, it
backs up and turns in a random direction.

## Wiring

Every pin number lives in [`config.py`](config.py). If you wire the robot
differently, change the numbers there and every program follows along.

### Motors (the board's motor driver)

| Motor | Maker Pi connector | Forward pin | Reverse pin |
|-------|--------------------|-------------|-------------|
| Right | M1                 | GP8         | GP9         |
| Left  | M2                 | GP11        | GP10        |

If a wheel spins backwards when it should go forward, swap that motor's
`FORWARD` and `REVERSE` pins in `config.py`. Run `motor-connection-test.py`
with the robot held up to see which wheel each pin drives.

### Built into the Maker Pi RP2040 (no wiring)

| Part                   | Pin(s)                | Notes |
|------------------------|-----------------------|-------|
| 2 NeoPixels            | GP18                  | Driven by MicroPython's built-in `neopixel` module |
| Piezo speaker          | GP22                  | |
| Blue GPIO status LEDs  | GP6, GP7, GP26, GP27, GP28 | Only these five are free; see the note below |

### VL53L0X time-of-flight distance sensor (I2C bus 0)

| Sensor pin | Maker Pi pin | Notes |
|------------|--------------|-------|
| SDA        | GP16         | I2C0 data |
| SCL        | GP17         | I2C0 clock |
| VIN, GND   | {{TODO: which header and voltage}} | |

The sensor answers at I2C address `0x29` (41).

### SSD1306 OLED display (SPI bus 0)

| Display pin | Maker Pi pin | Notes |
|-------------|--------------|-------|
| SCL         | GP2          | SPI clock (some modules label it D0 or SCK) |
| SDA         | GP3          | SPI data out, MOSI (some modules label it D1 or MOSI) |
| RES         | GP5          | Reset |
| DC          | GP1          | Data/command select |
| CS          | GP0          | Chip select |
| VCC, GND    | {{TODO: which header and voltage}} | |

**Why GP4 shows up in `config.py`:** the display never sends data back, but
SPI0 still claims a MISO (data-in) pin. If that pin lands on GP16, the
distance sensor's SDA line, every sensor read times out. We tested this on
the robot. `config.py` names the free pin GP4 so that can't happen, so
leave that setting in place.

**Why only five blue LEDs are free:** the Maker Pi RP2040 has a blue LED on 13
of its GPIO pins, but the display uses GP0-GP5 and the sensor uses GP16-GP17.
Turning one of those pins into an LED output cuts the part off from the
board. The old programs in this kit did this by mistake: one turned the
display's GP2/GP3 into LED outputs, and another did the same to the
sensor's GP16/GP17.

**Display speed:** `lib/ssd1306.py` switches the SPI bus to 10 MHz before
every write, so redrawing the whole screen takes about 2.5 ms (measured on
the robot).

## Files

The files are listed in a sensible order to try them: test one part at a
time, then put it all together.

| File | Purpose |
|------|---------|
| `config.py` | Every pin number and hardware setting, plus `init_display()`, which starts the SPI bus and returns the display. Every program imports it. |
| `stop-all-motors.py` | Stops both motors and silences the speaker. Run it if the robot keeps driving or beeping after a program crashes. |
| `motor-connection-test.py` | Spins one wheel at a time for 3 seconds, forward and then in reverse, and prints which wheel should be moving. Each step beeps, and the NeoPixels turn green for forward and red for reverse. Hold the robot up first. |
| `blue-leds-up-down.py` | Bounces a light up and down the five free blue LEDs. |
| `color-wheel.py` | Fades both NeoPixels smoothly around the color wheel. |
| `display-test.py` | Writes a message on the OLED and scrolls it across the screen. |
| `display-thinking-spot-logo-64x64.py` | Shows The Thinking Spot logo and name on the OLED. |
| `tof-display-test.py` | Prints each distance reading in millimeters and shows it on the OLED, along with the smallest reading so far. Move your hand in front of the sensor to watch it change, or touch the sensor to find its zero point. |
| `collision-avoidance-tof.py` | Collision avoidance without a standby screen: the robot drives as soon as the program starts. The blue LEDs show a distance bar (more lit LEDs means more room ahead), and the NeoPixels and speaker show what it is doing. |
| `main.py` | The full program, which runs at every power-up: standby with the logo and the distance, wave-to-start, collision avoidance, and status on the display, NeoPixels, and speaker. |
| `logo.py` | The 64x64 Thinking Spot logo and a `draw()` helper, shared by `main.py` and the logo program. Converted from `docs/kits/thinking-spot-bot/thinking-spot-logo-white-01.avif`. |
| `lib/VL53L0X.py` | Driver for the distance sensor. |
| `lib/ssd1306.py` | Driver for the OLED display. |
| `board.py` | One line, `name="pico"`, copied off the robot. No program in this kit uses it. |
| `upload-code.sh` | Copies the whole kit onto the robot in one step. |

## Lighting the NeoPixels

Every program uses the `NeoPixel` class built into MicroPython, so there is
no NeoPixel driver in `lib/`. You give each LED a color as
(red, green, blue), each part from 0 to 255, then call `write()` to send all
the colors at once:

```python
from machine import Pin
from neopixel import NeoPixel
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)
strip[0] = (0, 40, 0)    # first LED: dim green
strip[1] = (40, 0, 40)   # second LED: dim purple
strip.write()            # nothing lights up until we call write()
```

These LEDs expect their colors in GRB order, but the built-in driver
reorders them for you, so always write (red, green, blue). The driver has no
brightness setting, and 255 is very bright. That's why each program's
`set_color()` scales every color down by `NEOPIXEL_BRIGHTNESS`
(100 out of 255).

## What the robot shows

`main.py` uses the display, NeoPixels, and speaker together.
`collision-avoidance-tof.py` uses the same colors and sounds.

| What the robot is doing         | Display              | NeoPixels    | Speaker |
|---------------------------------|----------------------|--------------|---------|
| Powering up                     | Starting             | off          | rising "ready" chime |
| Standby, waiting for a hand     | Standby + distance   | slow rainbow | quiet |
| Hand seen, starting to drive    | Driving + distance   | green        | quick "go" chirp |
| Driving forward                 | Driving + distance   | green        | quiet |
| Backing up                      | Driving + distance   | purple       | quiet |
| Turning right                   | Driving + distance   | red          | short high beep |
| Turning left                    | Driving + distance   | blue         | short higher beep |
| Distance sensor not answering   | Sensor error         | red          | low buzz, repeating until it answers |
| Stopped (Stop or Ctrl+C)        | Stopped              | yellow       | quiet |

The display shows the distance in centimeters, or "Too far" when nothing is
within about 28 cm. That is the range these programs use, not a fault.

## Uploading

Quit Thonny first, then copy the whole kit onto the robot:

```bash
./upload-code.sh
```

The script finds the robot on its own. To pick a port yourself, run
`PORT=/dev/cu.usbmodemXXXX ./upload-code.sh`. It uploads `lib/`, then
`config.py`, then every program, and `main.py` last, so the robot never
starts a `main.py` whose helper files haven't arrived yet. At the end it
lists the files on the robot. The upload script never deletes anything, so
a file you removed from this folder stays on the robot until you delete it
in Thonny or with `mpremote fs rm`.

After that, run any program from Thonny (open the file and press F5), or
from a terminal:

```bash
mpremote connect auto run tof-display-test.py
```

## For Instructors, Mentors, and Volunteers

- **Estimated time:** {{TODO: not yet timed with a class}}.
- **Before class:** run `upload-code.sh` on each robot with Thonny closed,
  charge or replace the batteries, and power each robot up once to hear the
  "ready" chime and see the logo. Put robots on the floor before powering
  them up: a hand near the sensor starts them driving.
- **Tested on:** MicroPython v1.29.0 (2026-08-24) on the Maker Pi RP2040.
  The code needs firmware with the built-in `neopixel` module; the v1.17
  firmware this robot first shipped with didn't have it. If an old robot
  stops at boot with `ImportError: no module named 'neopixel'` (or
  `can't import name Neopixel`), its firmware and its code don't match:
  flash current MicroPython, then run `upload-code.sh`.
- **Common failure: "Sensor error" on the screen, red NeoPixels, and a low
  buzz.** The distance sensor stopped answering. Check its cable on GP16/GP17,
  then run `tof-display-test.py`. If this happens at power-up, `main.py` shows
  the error and stops; after fixing the cable, press Reset or turn the robot
  off and on.
- **Common failure: the robot won't leave standby.** The hand has to be
  *closer* than 10 cm, so exactly 10 cm doesn't count. The screen shows the
  distance the robot sees, which makes this easy to check.
- **Common failure: the display is black but the program runs.** Run
  `display-test.py`. If it fails with `ImportError: no module named
  'ssd1306'`, `lib/` wasn't uploaded; run `upload-code.sh` again. If you've
  written your own code, make sure it doesn't use GP0-GP5 for LEDs or
  anything else (see the wiring notes above).
- **Common failure: `upload-code.sh` says Thonny is holding the port, or
  mpremote says "no device found".** Quit Thonny completely (Cmd+Q on a Mac).
  Closing its window leaves it running and holding the robot's port.
- **Common failure: no sounds, but the NeoPixels still change color.**
  Check the buzzer's mute switch on the Maker Pi RP2040. It silences the
  speaker without any change to the code, and it's easy to flip by accident.
  With the switch on, you should hear the "ready" chime at every power-up.
- **Common failure: the robot keeps driving after a crash.** Run
  `stop-all-motors.py`.
- **Calibrate the distance sensor once per robot.** This robot's VL53L0X
  reads 70 mm, not 0, with a finger touching it, and other sensors read a
  little differently. The programs subtract `TOF_ZERO_DISTANCE` in
  `config.py` to get the real distance. Run `tof-display-test.py`, touch the sensor with a finger, and
  copy the "Smallest" number into `TOF_ZERO_DISTANCE`. If it's set too low,
  the robot thinks things are farther away than they are, and it waits too
  long to turn.
- **Worth checking once per robot:** `turn_right()` runs the right motor
  forward and the left motor backward. If those really are the right and
  left wheels, that spins the robot to the *left*, so the red/blue colors and
  the two beeps would be swapped. Watch one turn while the NeoPixels are
  red, and run `motor-connection-test.py` to see which wheel each pin
  drives. The robot picks a direction at random, so it avoids obstacles
  fine either way; only the turn colors and beeps would be mislabeled.
- **If a student gets stuck:** run `tof-display-test.py` (sensor and display)
  and `motor-connection-test.py` (motors) first. Most problems show up in one
  of those two.
