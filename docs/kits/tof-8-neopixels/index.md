# Time-of-Flight NeoPixel Kit

!!! mascot-welcome "Welcome, makers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Wave your hand over a tiny laser sensor and watch a strip of lights
    answer back. We'll start by blinking one LED and finish with eight
    different light shows that you control with your hand. Computational
    thinking is YOUR superpower — let's activate it!

This kit is a Raspberry Pi Pico on a breadboard with three things wired to
it: a VL53L0X distance sensor, a strip of 8 NeoPixel lights, and two push
buttons. The sensor measures how far away your hand is, and the strip
shows that distance with light.

## Summary

In this kit, we wire a time-of-flight distance sensor, a NeoPixel light
strip, and two buttons to a Raspberry Pi Pico. We test each part on its
own first, so we always know that the wiring works before we build on
it. Then we read the sensor, calibrate it, and turn its distance into
light on the strip. In the last two labs, we build eight display modes
that you switch with the buttons, and a demo that shows them all by
itself.

## Concepts Covered

This kit covers the following concepts:

1. GPIO pins and digital input
2. Pull-up resistors and push buttons
3. The I2C bus (SDA and SCL pins, device addresses, the I2C scanner)
4. Time-of-flight distance sensors
5. Zero-distance calibration and saving data to the Pico's flash memory
6. NeoPixel LEDs and RGB color values
7. Non-linear scales (mapping distance to a pixel with a square root)
8. LED animation and timing with `ticks_ms()`
9. Display modes chosen with buttons
10. Clean shutdown with `try`, `except KeyboardInterrupt` and `finally`

## Prerequisites

This kit builds on concepts from:

- [Chapter 3: MicroPython and Development Environment Setup](../../chapters/03-micropython-dev-environment/index.md) — running programs on the Pico with Thonny
- [Chapter 4: Control Flow, Functions, and Exception Handling](../../chapters/04-control-flow-functions/index.md) — loops, functions and `try`/`finally`
- [Chapter 8: Sensors and Data Input](../../chapters/08-sensors-data-input/index.md) — the time-of-flight sensor and calibration
- [Chapter 9: Display Systems and Visual Output](../../chapters/09-display-systems-output/index.md) — NeoPixel LEDs and colors

## What Is a Time-of-Flight Sensor?

A **time-of-flight sensor** measures distance by timing light. The
VL53L0X shoots out a tiny pulse of invisible infrared light. The light
bounces off your hand and comes back. The sensor times the round trip
and turns that time into a distance in millimeters.

Light is fast. It travels about 300 millimeters in one billionth of a
second. So the chip inside the sensor has to measure time in tiny
fractions of a billionth of a second. It does all of that on its own and
sends the Pico just the answer.

!!! mascot-thinking "Faster than you can blink"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Our sensor takes about 34 measurements every second. Each one is a
    pulse of light that leaves, bounces, and comes home again. Think
    about how many trips that is while you read this sentence!

The sensor talks to the Pico over the **I2C bus**, a pair of wires that
lets chips send numbers to each other. One wire, **SDA**, carries the
data. The other wire, **SCL**, carries a clock signal that keeps both
chips in step.

## Parts List

<!-- NOTE for Dan: no prices or purchase links yet. Add them with the
     purchasing-guide-generator skill rather than guessing. -->

| Part | Notes |
|---|---|
| Raspberry Pi Pico | Any RP2040 Pico works |
| VL53L0X time-of-flight sensor breakout | Answers at I2C address `0x29` |
| NeoPixel strip, 8 pixels | WS2812B-style, with DIN, +5V and GND wires |
| 2 momentary push buttons | The kind that only connect while you press them |
| Breadboard | Half-size or larger |
| Jumper wires | About 12 |
| USB cable | Powers the Pico, and the strip through VBUS |

## Wiring

### VL53L0X distance sensor

| Sensor pin | Pico pin | Notes |
|---|---|---|
| VIN | 3V3 OUT (pin 36) | 3.3 volts from the Pico |
| GND | GND (pin 38) | Any GND pin works |
| SDA | GP12 (pin 16) | I2C data |
| SCL | GP13 (pin 17) | I2C clock |

### NeoPixel strip

| Strip wire | Pico pin | Notes |
|---|---|---|
| DIN (data in) | GP0 (pin 1) | Pixel 0 is the pixel closest to DIN |
| +5V | VBUS (pin 40) | 5 volts straight from the USB cable |
| GND | GND (pin 3) | |

### Mode buttons

| Button | Pico pin | Other leg |
|---|---|---|
| NEXT | GP14 (pin 19) | GND |
| PREVIOUS | GP15 (pin 20) | GND |

#### Diagram: Time-of-Flight NeoPixel Kit Wiring

<figure markdown="span">
  ![Schematic of a Raspberry Pi Pico. On its left, a VL53L0X sensor connects SDA to GP12 and SCL to GP13, and two push buttons connect GP14 and GP15 to ground. On its right, GP0 drives the DIN pin of an 8-pixel NeoPixel strip. The Pico's 3V3 OUT pin powers the sensor's VIN and its VBUS pin powers the strip's +5V.](tof-8-neopixels-wiring.svg)
  <figcaption>The sensor and buttons are inputs on the left. The NeoPixel
  strip is the output on the right. The sensor runs on 3.3 V, and the strip
  runs on 5 V straight from USB.</figcaption>
</figure>

<!-- NOTE for Dan: add a real photo of the assembled breadboard here once
     one is taken. Never substitute a stock or AI-generated image. -->

!!! mascot-warning "Check which sensor you grabbed"
    ![Sparky with a warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    Lots of sensors are small purple boards with four pins. When we built
    this kit, a temperature sensor sat on GP12 and GP13 by mistake. Lab 2
    caught it in seconds: the probe found a chip at `0x44` instead of
    `0x29`. Read the label on the sensor before you rewire anything.

## The Labs

1. [Lab 1: Blink the Onboard LED](01-blink-on-board-led.md) — prove the
   Pico can run your programs, with no wiring at all
2. [Lab 2: Find the Sensor](02-probe.md) — check the sensor's wiring and
   make sure it really is a VL53L0X
3. [Lab 3: Press the Buttons](03-buttons-test.md) — read two buttons
   with the Pico's pull-up resistors
4. [Lab 4: Blink a NeoPixel](04-blink-neopixel-test.md) — your first
   color on the strip
5. [Lab 5: Test Every Pixel](05-color-test.md) — a rainbow that checks
   all 8 pixels
6. [Lab 6: Read the Distance](06-tof-test.md) — print the sensor's raw
   readings
7. [Lab 7: Calibrate the Sensor](07-calibrate-tof-sensor.md) — measure
   and save your sensor's zero point
8. [Lab 8: Show Distance with Light](08-display-dist-test.md) — light the
   pixel that matches your hand's distance
9. [Lab 9: Eight Display Modes](09-mode.md) — switch between eight light
   shows with the buttons
10. [Lab 10: The Hands-Free Demo](10-demo.md) — a demo that shows every
    mode by itself
11. [Lab 11: The Table Display](11-table-display.md) — a calm display that
    wakes up when a visitor waves

Teachers and volunteers: see the [Instructor Guide](instructor-guide.md).

## Uploading the Code

The code for this kit lives in
[`src/kits/tof-8-neopixels/`](https://github.com/dmccreary/stem-robots/tree/main/src/kits/tof-8-neopixels).
To copy the whole kit onto the Pico in one step, run
[`upload-code.sh`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/upload-code.sh)
from a terminal:

```bash
./upload-code.sh
```

The script copies the sensor driver, `config.py`, all eleven lab
programs, and `main.py`, which starts the Lab 10 demo at power-up. It
never touches `calibration.json`, the file that holds your sensor's zero
point, so you only calibrate once. You can also open any
lab in Thonny and press **Run**.

!!! mascot-celebration "Let's build it!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Eleven labs, one sensor, eight pixels, and a whole lot of light. By the
    end, you'll have a display that reacts to your hand in eight
    different ways. Let's go wire it up, engineers!
