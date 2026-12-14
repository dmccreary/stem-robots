# Time-of-Flight NeoPixel Kit Instructor Guide

This guide supports teachers, mentors, and volunteers running the
[Time-of-Flight NeoPixel Kit](index.md). It assumes familiarity with
running MicroPython programs on a Raspberry Pi Pico from Thonny, and with
the sensor and NeoPixel material in
[Chapter 8](../../chapters/08-sensors-data-input/index.md) and
[Chapter 9](../../chapters/09-display-systems-output/index.md).

## Learning Objectives

By the end of the kit, students will be able to:

1. **Verify** a sensor's wiring by interpreting an I2C scan and a
   chip-ID register read, and **diagnose** the common faults the probe
   reports (swapped lines, a missing device, the wrong device).
2. **Explain** why a pin with an internal pull-up reads 0 while a button
   is pressed, and **implement** edge detection so that one press is
   counted once.
3. **Measure** a sensor's zero-point offset, **justify** averaging over
   single readings, and **persist** the result to flash for later
   programs.
4. **Apply** a square-root mapping to convert distance into a pixel
   index, and **compare** it with a linear mapping in terms of
   resolution near the sensor.
5. **Design** a new display mode as a function of a normalized
   "closeness" value and **integrate** it into a table of mode functions.

## Background and Rationale

The kit is deliberately small: one sensor, one output device, and two
inputs on a bare Pico. That keeps the wiring to about a dozen jumpers and
leaves the class time for the ideas that transfer to every later kit:
bring-up before integration, calibration, mapping a measurement onto an
output, and organizing behavior into modes.

The lesson order follows a **test each part alone, then combine**
progression. Labs 1 to 6 each exercise one subsystem in isolation, so a
fault is always local to the newest part. Lab 7 produces an artifact,
`calibration.json`, that Labs 8 to 10 consume. Students see a real data
dependency between programs, not twelve independent demos. Labs 9 and 10
share eight mode functions with an identical signature, so Lab 10 changes
only the mode-selection policy (a timer instead of buttons). That is a
concrete example of separating *what to draw* from *when to draw it*.

Two quirks of the hardware are built into the lessons rather than hidden.
The first is the zero-point offset: a VL53L0X reports roughly 26 to 30 mm
with a finger on its window. The second is a raw reading of 0 that
appeared occasionally, with no target present, during this kit's
bring-up. Both turn sensor error into something students observe,
measure, and handle in code.

## Time and Materials

### Suggested schedule

| Session | Labs | Time | Focus |
|---|---|---|---|
| 1 | 1 to 5 | 60 to 75 min | Wiring, probe, buttons, NeoPixel tests |
| 2 | 6 to 8 | 50 to 60 min | Raw readings, calibration, distance display |
| 3 | 9 to 10 | 45 to 60 min | Display modes, mode design, demo |

### Materials for a class of 20 to 24 (pairs)

| Item | Quantity | Notes |
|---|---|---|
| Raspberry Pi Pico with headers | 12 | Plus 1 or 2 spares |
| VL53L0X breakout | 12 | Plus 2 spares; label them (see below) |
| 8-pixel NeoPixel strip | 12 | |
| Momentary push buttons | 24 | Two per kit |
| Half-size breadboard | 12 | |
| Male-to-male jumper wires | about 150 | About 12 per kit plus spares |
| USB cable (data, not charge-only) | 12 | |
| Computer with Thonny | 12 | One per pair |

## Preparation Steps

1. **Flash MicroPython** onto every Pico (the kit was tested on
   MicroPython 1.29).
2. **Clear reused boards.** A Pico from another kit may still hold a
   `main.py` that starts at power-up and drives pins this kit uses. Run
   `mpremote fs ls` and delete leftover files first.
3. **Upload the kit** to each board with `./upload-code.sh`. It finds the
   Pico's port by itself. Quit Thonny first, since the script refuses to
   run while Thonny holds the port.
4. **Separate look-alike sensors.** Many I2C breakouts are small purple
   boards with four pins. Keep VL53L0X boards in their own labeled bin.
5. **Decide on calibration.** Either run Lab 7 on each board ahead of
   time, or let students do it as a lesson. Programs fall back to a
   default zero point of 30 mm until `calibration.json` exists.

!!! note "Classroom Management Tip"
    Have each pair run Lab 2 before anything else after wiring. The probe
    reports faults in plain language, and it reduces "it doesn't work"
    questions to a specific message you can respond to.

## Delivery Guide

### Session 1: Bring-up (Labs 1 to 5)

- **Lab 1 (10 min).** Confirms the toolchain with no wiring. Pairs that
  cannot connect here have a cable or Thonny interpreter problem, not a
  code problem.
- **Lab 2 (15 min).** Students wire the sensor and run the probe.
  Discuss I2C addresses and why a scan alone is not proof of identity.
- **Lab 3 (15 min).** Students wire the buttons. Expect the question
  "why is pressed 0?" Use it to introduce pull-up resistors.
- **Labs 4 and 5 (20 min).** Students wire the strip. Lab 5 doubles as a
  hardware inspection: the first dark pixel locates a fault in the chain.

### Session 2: Measurement (Labs 6 to 8)

- **Lab 6 (15 min).** Have students touch the sensor and read the lowest
  value. The non-zero result motivates the next lab.
- **Lab 7 (15 min).** Calibration takes 10 seconds. Ask pairs to
  calibrate twice and compare; differences of a millimeter or two are
  normal.
- **Lab 8 (20 min).** Have students work one row of the printed pixel
  table by hand to connect the formula to the output.

### Session 3: Design (Labs 9, 10 and 11)

- **Lab 9 (30+ min).** After exploring the eight modes, students write
  their own mode. This is the most open-ended part of the kit and works
  well as a short design challenge.
- **Lab 10 (15 min).** Students compare the demo's loop with Lab 9's loop
  and identify what changed.
- **Lab 11 (optional, 20 min).** The table display introduces state
  machines and long presses. It suits students who finish early, or a
  class preparing the kit for an open house.

### Common student questions and issues

| Symptom or question | Cause | Response |
|---|---|---|
| Probe finds `0x44` (or another address) instead of `0x29` | A different sensor is on the bus | The probe names likely chips; check the board's label |
| "Touching reads 27, not 0" | The sensor's zero-point offset | This is what Lab 7 measures |
| Readings of about 8190 | No target in range | Not a distance; the programs treat it as "nothing there" |
| An isolated 0 among 8190s | A sensor glitch | Not a distance; the programs skip it |
| NEXT goes backwards | Buttons reversed relative to `config.py` | Swap `NEXT_BUTTON_PIN` and `PREVIOUS_BUTTON_PIN` |
| Strip doesn't change | Missing `strip.write()` | Colors are buffered until `write()` |
| Pixels after a certain point stay dark | Broken pixel or data joint | Inspect the first dark pixel and the wire before it |
| `upload-code.sh` says the port is in use | Thonny is connected | Quit Thonny and run the script again |

!!! warning "Common Student Misconception"
    Students often read the square-root scale as "the sensor is less
    accurate far away." The sensor's resolution is unchanged; the
    *display* deliberately allocates more pixels to near distances, where
    hand movements are small. Lab 8's "Try It Yourself" linear comparison
    makes the distinction concrete.

## Running the Kit as a Table Display

`upload-code.sh` installs a `main.py` that runs the Lab 10 demo at
power-up, which cycles through all eight modes continuously. For a kit
that sits unattended beside volunteers all day, `11-table-display.py` is
calmer: it waits with a dim animation and plays only when a visitor
waves. Install it as the power-up program with
`mpremote cp 11-table-display.py :main.py`; running `upload-code.sh`
again restores the demo. Students can read how it works in
[Lab 11: The Table Display](11-table-display.md). The table below
describes `11-table-display.py`.

| What volunteers see | What it means |
|---|---|
| A dim rainbow breathing every 6 seconds, with a white sweep every 20 seconds | Waiting for a visitor |
| One of the eight modes at normal brightness | A hand is within 50 cm, or someone pressed a button |
| A one-second fade back to the rainbow | No hand for 10 seconds |
| One dim blue pixel | Quiet mode is on |
| One steady red pixel | The distance sensor was not found at power-up |

- **Placement.** Lay the kit with the sensor facing up. Anything farther
  than 50 cm, such as the ceiling, counts as no visitor.
- **Quiet mode.** Holding either button for 2 seconds toggles quiet mode,
  which turns off the waiting animation but still plays for visitors.
  It resets to off when the Pico restarts, so a fresh power-up always
  starts in the attract display.
- **Recovery.** A steady red pixel indicates a sensor fault at power-up.
  Reseat the sensor's four wires and unplug and replug the USB cable; if
  it persists, run `02-probe.py` from a laptop.

## Differentiation Notes

**Supporting students who are struggling:**

- Assign roles within each pair (wirer, typist, tester) and rotate them
  every lab.
- Provide one pre-wired reference board per table so a pair can isolate
  whether a fault is in their wiring or their code.
- In Labs 9 and 10, focus on changing constants (`BRIGHTNESS`,
  `MODE_SECONDS`, the heartbeat rate) before writing new functions.

**Extending advanced students:**

- Replace the polled buttons with `Pin.irq()` interrupt handlers and
  time-based debouncing.
- Add a moving-average filter to `read_closeness()` and compare jitter
  with and without it.
- Redesign the waiting animation in `11-table-display.py`, keeping it noticeable from
  across a room but low-distraction for someone seated beside it.
- Measure the sensor's real maximum range for a hand and justify a new
  `TOF_MAX_DISTANCE`.

## Assessment

### Formative

- Each lab ends with **Check Your Understanding** questions suited to an
  exit ticket.
- Use the probe's output as a checkpoint: each pair shows you
  `OK: this is a VL53L0X` before starting Lab 3.
- During Lab 8, ask each pair to predict which pixel lights for a given
  distance, then test the prediction.

### Summative: design a new display mode

Students write a new mode function for `09-mode.py`, add it to `MODES`,
and explain it to another pair.

| Criterion | Exemplary (4) | Proficient (3) | Developing (2) | Beginning (1) |
|---|---|---|---|---|
| **Function** | Mode runs without errors, responds smoothly across the whole range, and handles "nothing in range" sensibly | Mode runs and responds across most of the range | Mode runs but responds only partly or erratically | Mode does not run or does not respond to the hand |
| **Use of closeness** | Maps closeness to a clearly chosen visual property and can explain the mapping | Maps closeness to a visual property | Uses closeness, but the effect is hard to see | Does not use closeness |
| **Code quality** | Uses existing helpers (`dim`, `color_wheel`), clear names, and comments on non-obvious lines | Readable, with some comments | Works, but is hard to follow | Largely copied without changes |
| **Debugging process** | Tested in small steps and can describe a bug found and fixed | Tested and fixed problems with some help | Needed significant help to find problems | Did not test or debug |
| **Explanation** | Explains the mode's design and the reason for its mapping to peers | Explains what the mode does | Describes the mode with prompting | Cannot describe the mode |

*Sample work at the Proficient level:* a "fill from both ends" mode in
which the number of lit pixels grows with closeness. It works across the
range and is commented, but the student chose the color arbitrarily and
did not consider how the mode looks with no hand present.

## Accessibility and Inclusion

- **Physical accessibility.** The main interaction is a hand wave, which
  does not need fine motor control. The two push buttons can be replaced
  by larger arcade-style buttons on the same pins with no code change.
- **Color vision.** Lab 8 uses green and red, and Lab 9's Heat Map mode
  runs green to red. Both are hard to tell apart for students with a
  common form of color vision deficiency. The colors are constants in
  each program and can be changed, for example to blue and orange.
- **Flashing light.** Lab 7 flashes the strip three times, and Lab 9's
  Sparkle mode flickers rapidly. Ask about photosensitivity before
  class; Sparkle can be removed from `MODES` in one line.
- **Participation equity.** Rotate wiring, typing, and testing roles each
  lab so that the most confident student in a pair does not do all of the
  hands-on work.
- **Language access.** The wiring schematic, the wiring tables, and the
  mode table in Lab 9 carry most of the content visually. The probe's
  messages are short and consistent, which helps students who are still
  building English vocabulary.
