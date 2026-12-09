# RPM Lab Kit

A standalone bench lab for measuring and controlling motor speed. A bare
Raspberry Pi Pico on a breadboard drives one geared hobby motor through an
L293D H-bridge chip, and a potentiometer on ADC0 sets the speed. A slotted IR
sensor on GP0 straddles the 20-slot encoder disc on the motor shaft, and its
signal turns on and off as each slot passes. Students go from reading raw sensor pulses, to
counting them with an interrupt, to calculating RPM (revolutions per minute),
to a closed-loop program that holds a target speed even when the wheel is
loaded. A 1.28" round GC9A01 display (240x240) turns the final program into a
live speedometer.

This is not a driveable robot (no chassis), so the directory has no `-bot`
suffix. The encoder disc is the black 20-slot disc that ships with 2WD
"smart car" chassis kits; it's the part the main robot build discards.

## Wiring

All pin numbers below are the defaults in [`config.py`](config.py). If your
breadboard uses different GPIO pins, change `config.py` and every lesson
follows.

### L293D motor driver (channel 2, right side of the chip)

| L293D pin | Connects to | Notes |
|---|---|---|
| 16 (VCC1, logic supply) | 5V (Pico VBUS, pin 40) | Must be 4.5V or more -- not 3.3V |
| 15 (IN4) | GP16 (pin 21) | `MOTOR_PIN` -- PWM here sets the motor power |
| 14 (OUT4) | Motor lead A | |
| 13, 12 (GND) | GND | Also the chip's heat sink -- use them |
| 11 (OUT3) | Motor lead B | |
| 10 (IN3) | GND | One direction only, so this input stays LOW |
| 9 (EN3,4) | 5V (Pico VBUS, pin 40) | Tied HIGH so channel 2 is always enabled |
| 8 (VCC2, motor supply) | Motor battery pack + only (6V-12V) | On the left side, but it powers both channels -- see the power note below |

The motor only spins one way, so the Pico drives a single L293D input. GP16
is pin 21, in the lower-right corner of the Pico with the USB port at the
top. The L293D accepts the Pico's 3.3V signal on IN4 directly; no level
shifter is needed. Channel 1 (pins 1-7) is unused, except that pin 8 (VCC2)
must still get motor power.

**Power note:** power the motor from its own battery pack, not the Pico's USB
5V. Pick a pack about 2V above the motor's rated voltage: 4xAA (6V) for a
3-6V TT gear motor, 12V for a 12V motor. Battery + goes to pin 8 only; battery - goes to the GND rail shared with
the Pico. Put a 100-470 µF electrolytic capacitor from pin 8 to GND (stripe
to GND, rated 16V or more) and a 0.1 µF ceramic capacitor across the motor terminals. In bench
testing, a motor on USB 5V stalled at half power and froze the Pico within
half a second at full power, because the motor's starting current pulled the
USB supply down. The L293D also drops roughly 1.5-2.5V across its output
transistors, so on 5V the motor only sees about 3V. In bench testing one
motor only buzzed on a 6V pack through the L293D but ran well on 12V.
See `docs/kits/rpm-lab/l293d-single-motor-schematic.svg`.

### IR wheel sensor

| Sensor pin | Pico pin | Notes |
|---|---|---|
| VCC | 3V3 OUT (pin 36) | Use 3.3V, **not** VBUS, so the signal never puts 5V on a GPIO |
| GND | GND | |
| DO / OUT | GP0 (pin 1) | `SPEED_SENSOR_PIN`, turns on and off as the wheel turns |

`PULSES_PER_REVOLUTION` in `config.py` is 20, one pulse per slot. To check
it, run `04-count-pulses.py`, turn the wheel exactly once by hand, and read
the count. Mount the sensor so the disc spins through its slot without
touching either side.

### Speed potentiometer

| Pot pin | Pico pin |
|---|---|
| One outer leg | 3V3 OUT (pin 36) |
| Wiper (middle) | GP26 / ADC0 (pin 31) |
| Other outer leg | GND |

### GC9A01 round display (SPI0)

Same wiring as the other GC9A01 kits in this repo (`max98357a-amp`,
`smartwatch-compass-hmc5883l`), and none of it overlaps the sensor, motor, or
pot pins. The display's signal wires land on five neighboring Pico pins:
physical pins 4-7 are GP2-GP5, pin 8 is a GND, and pin 9 is GP6, so a
ribbon of jumpers goes straight down one side of the Pico.

| Display pin | Pico pin |
|---|---|
| VCC | 3V3 OUT (pin 36) |
| GND | GND |
| SCL / CLK | GP2 (pin 4) |
| SDA / MOSI | GP3 (pin 5) |
| DC | GP4 (pin 6) |
| CS | GP5 (pin 7) |
| RST | GP6 (pin 9) |

## Files

| File | Purpose |
|---|---|
| `01-probe.py` | Wiring check with the motor held off. Prints every sensor 0/1 change as you turn the wheel by hand (the onboard LED follows it) and the pot reading every half second. One full turn should show about 2 x `PULSES_PER_REVOLUTION` changes. |
| `02-motor-test.py` | Drives the motor through the L293D at half of `MAX_POWER_LEVEL`, then at `MAX_POWER_LEVEL`, then stops. |
| `03-pot-speed.py` | Maps the pot (0-65535) onto PWM duty so the dial controls motor speed. |
| `04-count-pulses.py` | Introduces a GPIO interrupt (`Pin.irq`) with debounce to count pulses. Turn the wheel by hand; one turn = `PULSES_PER_REVOLUTION` pulses. |
| `05-measure-rpm.py` | Pot sets power; the program counts pulses for one second and converts to RPM. Prints `power` and `rpm` for Thonny's Plotter. |
| `06-rpm-vs-power.py` | Automatic experiment: sweeps power 0-100% in 10% steps and prints a `power,rpm` CSV table to graph in a spreadsheet. Finds the stall point. |
| `07-hold-target-rpm.py` | Closed loop. The pot now sets a *target* RPM and a feedback loop adjusts power to hold it, even when you pinch the wheel. |
| `08-display-test.py` | Confirms the round display's wiring: a dotted ring, "RPM LAB", and "display OK". |
| `09-rpm-gauge.py` | The combined final program: `07`'s feedback loop plus a live speedometer -- a green arc that grows with RPM, big RPM digits, and the target underneath. |
| `10-pot-speed-display.py` | Open-loop dashboard: the pot sets the motor power directly (like `05`), and the display shows a yellow power arc, big RPM digits, and the power percent. Pinch the wheel and the RPM drops because nothing corrects it. |
| `lib/gc9a01.py`, `lib/vga1_8x16.py`, `lib/vga1_bold_16x32.py` | GC9A01 driver (Russ Hughes, MIT) and two bitmap fonts, copied unchanged from `smartwatch-compass-hmc5883l/lib/`. Only lessons 08-09 need them. |
| `config.py` | Every pin and constant the kit uses, including `PULSES_PER_REVOLUTION`, `DEBOUNCE_US`, `MAX_TARGET_RPM` and `CONTROL_GAIN`. |
| `main.py` | Demo mode at power-up: runs `10-pot-speed-display.py`, so the kit works as soon as it gets power. |
| `upload-code.sh` | Uploads `lib/`, `config.py`, every numbered lesson, and `main.py` in one pass. |

The kit powers up in **demo mode**. `main.py` runs `10-pot-speed-display.py`,
so the pot sets the motor speed and the display shows power and RPM. Turn the
pot to zero before plugging in if you don't want the wheel to move right
away. To run a lesson instead, press Stop (or Ctrl+C) in Thonny: the demo
stops the motor and clears the display. To turn demo mode off for good:

```bash
mpremote fs rm :main.py
```

## Uploading

```bash
./upload-code.sh                              # finds the Pico automatically
PORT=/dev/cu.usbmodem1101 ./upload-code.sh    # or name the port yourself
```

After that, any script can be run directly from Thonny (open the file,
press F5), or headlessly:

```bash
mpremote connect auto run 01-probe.py
```

## How RPM is calculated

The sensor gives one rising edge for each pulse. Over a sample
period of `SAMPLE_PERIOD_MS` milliseconds:

```
RPM = (pulses / PULSES_PER_REVOLUTION) * (60000 / SAMPLE_PERIOD_MS)
```

With 20 pulses per turn and a 1-second sample, each pulse is worth 3 RPM, so
readings move in steps of 3. `07-hold-target-rpm.py` samples every 250 ms to
react faster (and `09-rpm-gauge.py` does the same), so its readings move in steps of 12 RPM and look jumpier.
That trade-off between speed and resolution is a good discussion point.

## For Instructors, Mentors, and Volunteers

- **Estimated time:** about 115 minutes for lessons 01-10, or two 55-minute
  sessions (01-04 wiring and counting, then 05-10 RPM, control, and display).
- **Before class:** flash MicroPython onto each Pico, run `upload-code.sh`,
  and press each encoder disc firmly onto its motor shaft and center it in the
  sensor slot. Confirm
  `PULSES_PER_REVOLUTION` with `04-count-pulses.py` and one hand turn.
- **Common failure -- RPM reads about double what it should:** the sensor is
  counting both edges of each pulse or chattering at the edge. Check that the
  lesson uses `Pin.IRQ_RISING` (not both edges) and raise `DEBOUNCE_US`.
- **Common failure -- RPM is always 0 but the motor spins:** the disc isn't
  passing through the sensor slot, or the sensor's sensitivity is off. Run
  `01-probe.py` and turn the wheel by hand; the module's onboard LED and the
  Pico's LED should blink with each pulse.
- **Common failure -- the Pico freezes or disconnects when the motor
  starts:** the motor is sharing the Pico's USB 5V and its starting current
  browns out the Pico. Give pin 8 its own battery pack, with its ground tied
  to the Pico ground, and add the 100-470 µF capacitor.
- **Common failure -- the motor buzzes but doesn't turn:** the motor supply is
  too low. The L293D drops about 2V, so a 6V pack can leave a motor with too
  little to start. Use a pack about 2V above the motor's rating (12V worked in
  testing), and keep `MAX_POWER_LEVEL` at 50% so the motor doesn't overheat.
- **Common failure -- the motor works in 01-07 but not in 08 or 09:** the
  display's SPI bus has claimed GP16 as its MISO pin. `config.py` must pass
  `miso=Pin(DISPLAY_MISO_PIN)` (GP20) when it creates the SPI bus.
- **Common failure -- `upload-code.sh` stops with "Thonny is holding the
  Pico's port", or mpremote says "no device found" or "may be in use":** quit
  Thonny completely (Cmd+Q on a Mac; closing the window leaves it running and
  holding the port). The script checks for Thonny before uploading. If Thonny
  is closed, check that `PORT` names a port that exists (`mpremote connect
  list`).
- **Common failure -- motor won't turn at all:** L293D pin 16 (logic supply)
  is on 3.3V instead of 5V, pin 8 (motor supply) has no power, EN3,4
  (pin 9) is floating, or IN3 (pin 10) isn't on GND. Run
  `02-motor-test.py`.
- **Common failure -- `07` overshoots and wobbles:** `CONTROL_GAIN` is too
  high for that motor. Halve it. (The kit ships with 15, tuned for the 50%
  power cap.) A motor that needs about 30% power just to start will always
  lurch a little at low target speeds. If it's slow to reach the target, double it.
  Letting students tune this is the point of the lesson.
- **Common failure -- display stays black:** run `08-display-test.py`. Check
  that `lib/` was uploaded (an `ImportError: gc9a01` means it wasn't) and that
  DC and CS aren't swapped on GP4/GP5.
- **If a student gets stuck:** run `01-probe.py` first and read its output
  before debugging anything else.
