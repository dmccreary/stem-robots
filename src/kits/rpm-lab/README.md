# RPM Lab Kit

A standalone bench lab for measuring and controlling motor speed. A bare
Raspberry Pi Pico on a breadboard drives one geared hobby motor through an
L293D H-bridge chip, and a potentiometer on ADC0 sets the speed. A slotted IR
sensor on GP0 straddles the 20-slot encoder disc on the motor shaft, and its
signal turns on and off as each slot passes. Students go from reading raw sensor pulses, to
counting them with an interrupt, to calculating RPM (revolutions per minute),
to a closed-loop program that holds a target speed even when the wheel is
loaded.

This is not a driveable robot (no chassis), so the directory has no `-bot`
suffix. The encoder disc is the black 20-slot disc that ships with 2WD
"smart car" chassis kits; it's the part the main robot build discards.

## Wiring

All pin numbers below are the defaults in [`config.py`](config.py). If your
breadboard uses different GPIO pins, change `config.py` and every lesson
follows.

### L293D motor driver (channel 1)

| L293D pin | Connects to | Notes |
|---|---|---|
| 1 (EN1,2) | 5V (Pico VBUS, pin 40) | Tied HIGH so channel 1 is always enabled |
| 2 (IN1) | GP14 (pin 19) | `MOTOR_FORWARD_PIN` -- PWM here = forward |
| 3 (OUT1) | Motor lead A | |
| 4, 5 (GND) | GND | Also the chip's heat sink -- use them |
| 6 (OUT2) | Motor lead B | |
| 7 (IN2) | GP15 (pin 20) | `MOTOR_REVERSE_PIN` -- PWM here = reverse |
| 8 (VCC2, motor supply) | 5V (VBUS) or a 4xAA pack | See the power note below |
| 16 (VCC1, logic supply) | 5V (Pico VBUS, pin 40) | Must be 4.5V or more -- not 3.3V |

The L293D accepts the Pico's 3.3V signals on IN1/IN2 directly; no level
shifter is needed. Channel 2 (pins 9-15) is unused.

**Power note:** the L293D drops roughly 1.5-2.5V across its output
transistors, so a hobby gear motor fed from 5V USB power only sees about 3V
and runs slowly. That's fine for this lab. For a faster motor, feed pin 8
from a 4xAA pack (6V) and connect the pack's ground to the Pico ground.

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

## Files

| File | Purpose |
|---|---|
| `01-probe.py` | Wiring check with the motor held off. Prints every sensor 0/1 change as you turn the wheel by hand (the onboard LED follows it) and the pot reading every half second. One full turn should show about 2 x `PULSES_PER_REVOLUTION` changes. |
| `02-motor-test.py` | Drives the motor forward, stop, reverse through the L293D at half power. |
| `03-pot-speed.py` | Maps the pot (0-65535) onto PWM duty so the dial controls motor speed. |
| `04-count-pulses.py` | Introduces a GPIO interrupt (`Pin.irq`) with debounce to count pulses. Turn the wheel by hand; one turn = `PULSES_PER_REVOLUTION` pulses. |
| `05-measure-rpm.py` | Pot sets power; the program counts pulses for one second and converts to RPM. Prints `power` and `rpm` for Thonny's Plotter. |
| `06-rpm-vs-power.py` | Automatic experiment: sweeps power 0-100% in 10% steps and prints a `power,rpm` CSV table to graph in a spreadsheet. Finds the stall point. |
| `07-hold-target-rpm.py` | The combined final program. The pot now sets a *target* RPM and a feedback loop adjusts power to hold it, even when you pinch the wheel. |
| `config.py` | Every pin and constant the kit uses, including `PULSES_PER_REVOLUTION`, `DEBOUNCE_US`, `MAX_TARGET_RPM` and `CONTROL_GAIN`. |
| `upload-code.sh` | Uploads `config.py` and every numbered lesson in one pass. |

The kit intentionally has no `main.py`. `07-hold-target-rpm.py` is the
mastery program, and it spins a motor, so it should only run when a student
starts it. To make it run on power-up anyway:

```bash
mpremote fs cp 07-hold-target-rpm.py :main.py
```

## Uploading

```bash
./upload-code.sh                       # default port /dev/cu.usbmodem101
PORT=/dev/ttyACM0 ./upload-code.sh     # Linux
```

After that, any script can be run directly from Thonny (open the file,
press F5), or headlessly:

```bash
mpremote connect /dev/cu.usbmodem101 run 01-probe.py
```

## How RPM is calculated

The sensor gives one rising edge for each pulse. Over a sample
period of `SAMPLE_PERIOD_MS` milliseconds:

```
RPM = (pulses / PULSES_PER_REVOLUTION) * (60000 / SAMPLE_PERIOD_MS)
```

With 20 pulses per turn and a 1-second sample, each pulse is worth 3 RPM, so
readings move in steps of 3. `07-hold-target-rpm.py` samples every 250 ms to
react faster, so its readings move in steps of 12 RPM and look jumpier.
That trade-off between speed and resolution is a good discussion point.

## For Instructors, Mentors, and Volunteers

- **Estimated time:** about 90 minutes for lessons 01-07, or two 50-minute
  sessions (01-04 wiring and counting, then 05-07 RPM and control).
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
- **Common failure -- motor won't turn at all:** L293D pin 16 (logic supply)
  is on 3.3V instead of 5V, or EN1 (pin 1) is floating. Run
  `02-motor-test.py`.
- **Common failure -- `07` overshoots and wobbles:** `CONTROL_GAIN` is too
  high for that motor. Halve it. If it's slow to reach the target, double it.
  Letting students tune this is the point of the lesson.
- **If a student gets stuck:** run `01-probe.py` first and read its output
  before debugging anything else.
