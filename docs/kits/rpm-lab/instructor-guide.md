# RPM Lab Instructor Guide

This guide supports teachers, mentors, and volunteers running the
[RPM Lab](index.md). It assumes familiarity with MicroPython on the Raspberry
Pi Pico and with the PWM and H-bridge material in
[Chapter 7](../../chapters/07-pwm-motor-speed-actuators/index.md).

## Learning Objectives

By the end of the lab, students will be able to:

1. **Explain** how a slotted optical sensor converts shaft rotation into a
   pulse train, and **calculate** RPM from a pulse count, a pulses-per-revolution
   constant, and a sample period.
2. **Implement** a GPIO interrupt handler with time-based debouncing, and
   **justify** why interrupts are preferred over polling for counting fast events.
3. **Collect and analyze** power-versus-RPM data to **identify** the motor's
   stall threshold and the non-linear regions of its response.
4. **Distinguish** open-loop from closed-loop control by **comparing** how each
   responds to a mechanical load on the wheel.
5. **Tune** a feedback gain and **evaluate** the trade-off between response
   speed and stability.

## Background and Rationale

Every driveable kit in this curriculum sets motor speed open-loop: a PWM duty
cycle is chosen and the program trusts that the motor responds as expected.
Students discover the limits of that approach when two "identical" motors
drive a robot in a curve, a problem the course otherwise handles with manual
trim values. The RPM Lab isolates a single motor on the bench so students can
measure that behavior directly and then close the loop themselves.

The lab deliberately reuses the 20-slot encoder disc that ships with 2WD
smart car chassis kits and is otherwise discarded, so the incremental
hardware cost is a slotted IR sensor module and an L293D chip. The final
program uses an integrating ("nudge the power by gain × error") controller
rather than a full PID loop. It is short enough to read in one sitting, and
it holds speed under load without the steady-state error a pure proportional
controller would show. The
[PID Feedback Loop Tuner MicroSim](../../sims/pid-feedback-loop-tuner/index.md)
is a natural extension for students ready for derivative and integral terms.

## Time and Materials

**Time:** about 115 minutes, or two 55-minute sessions (Steps 1–4, then
Steps 5–9).

**Materials for a class of 24 students working in pairs (12 stations):**

| Item | Quantity | Notes |
|---|---|---|
| Raspberry Pi Pico with MicroPython | 12 | Plus USB cables |
| Half-size breadboard | 12 | |
| L293D motor driver IC | 12 (+2 spares) | Chips are easily damaged by miswiring |
| Geared hobby motor with 20-slot encoder disc | 12 | From 2WD smart car chassis kits |
| Slotted IR speed sensor module | 12 (+2 spares) | Digital output (DO) pin required |
| 10K potentiometer | 12 | |
| 1.28" GC9A01 round display (240x240) | 12 | SPI; same module as the smartwatch compass kit |
| Motor battery pack (6V-12V, matched to the motor) | 12 (+ spare cells) | Motor power only; USB 5V browns out the Pico when the motor starts. Use the motor's rated voltage plus about 2V. |
| 100-470 µF electrolytic capacitor, 16V+ | 12 | From L293D pin 8 to GND, stripe to GND |
| 0.1 µF ceramic capacitor | 12 | Across the motor terminals |
| Jumper wires | about 180 | About 15 per station |
| Computers with Thonny | 12 | Plotter view is used in Steps 5 and 7 |

## Preparation Steps

1. Flash MicroPython onto every Pico.
2. Quit Thonny (Cmd+Q on a Mac; closing the window is not enough), then run
   `src/kits/rpm-lab/upload-code.sh` against each Pico so `config.py`, all
   ten lessons, the `lib/` display driver, and `main.py` are on the device.
   `main.py` puts the kit in demo mode: at power-up it runs
   `10-pot-speed-display.py`. Turn each pot to zero before handing out kits,
   and show students that pressing Stop in Thonny ends the demo.
3. Press each encoder disc firmly onto its motor shaft and mount the motor so
   the disc passes through the center of the sensor slot without rubbing.
4. Build one reference station and run `01-probe.py` and `04-count-pulses.py`
   to confirm 20 pulses per hand-turned revolution.
5. Run `06-rpm-vs-power.py` on the reference station and note the full-power
   RPM. If it is below 150, lower `MAX_TARGET_RPM` in `config.py` on every
   Pico so the final lesson never asks for an unreachable speed.
6. Check each station's motor battery. The pack should be about 2V above the
   motor's rated voltage, because the L293D loses about 2V. `config.py` caps
   `MAX_POWER_LEVEL` at 50% so a small motor on 12V does not overheat; raise
   it only if you use a lower-voltage pack.

## Delivery Guide

| Segment | Time | Facilitation notes |
|---|---|---|
| Wiring and probe (Step 1) | 20 min | Check every L293D orientation (notch) and that the sensor is on 3.3V before students power up. |
| Motor and pot (Steps 2–3) | 15 min | Ask students to find the power level at which the motor first moves. Record it for Step 6. If a Pico freezes when the motor starts, the motor is on USB power instead of its own battery. |
| Interrupts (Step 4) | 15 min | Contrast with the polling loop in Step 1. Ask why printing inside a handler is unsafe. |
| RPM and experiment (Steps 5–6) | 20 min | Have pairs graph their data and compare curves across stations. |
| Closed loop (Step 7) | 20 min | Have students pinch the wheel under both `05` and `07` and describe the difference. |
| Display and speedometer (Steps 8–10) | 25 min | Discuss why `09` redraws only changed arc segments. A black screen is almost always a missing `lib/` upload or swapped DC/CS wires. |

**Common student questions:**

- *"Why does the RPM jump in steps?"* With 20 slots and a 1-second sample,
  each pulse is worth 3 RPM. The 250 ms control period in Step 7 makes each
  pulse worth 12 RPM, which is why that output looks noisier.
- *"Why does my RPM read double?"* The handler is triggering on both edges or
  the edge is chattering. Confirm `Pin.IRQ_RISING` and raise `DEBOUNCE_US`.
- *"Why don't two stations get the same curve?"* Motor, gearbox, and L293D
  voltage drop all vary. This is the same variation that makes robots curve.

!!! warning "Common Student Misconception"
    Students often assume that 50% power means 50% of top speed. The Step 6
    data usually shows a dead band at low power and a flattening curve near
    full power, which is a good prompt for discussing why feedback is needed.

## Differentiation Notes

- **Supporting students:** provide a pre-wired L293D station so the pair can
  focus on code, and pair Step 4 with a hand-turn demonstration on a projector.
- **Extending students:** have them add a yellow tick mark on the `09` gauge
  at the target RPM, or modify `07-hold-target-rpm.py` to log
  target and actual RPM to a CSV file, add a derivative term, or measure the
  time between pulses (period measurement) instead of counting pulses, and
  compare the resolution of the two methods at low speed.

## Assessment

**Formative:** check each pair's pulses-per-revolution reading in Step 4 and
their graph in Step 6 before they move on.

**Summative rubric:**

| Criterion | Exemplary (4) | Proficient (3) | Developing (2) | Beginning (1) |
|---|---|---|---|---|
| RPM calculation | Derives the formula and explains the effect of sample period on resolution | Applies the formula correctly | Applies the formula with unit errors | Cannot connect pulses to RPM |
| Interrupts and debouncing | Explains why handlers must be short and why debouncing is needed | Uses the handler correctly and explains debouncing | Runs the code but cannot explain it | Cannot get pulses to count |
| Data analysis (process) | Identifies stall point and non-linearity and explains causes | Identifies stall point from the graph | Produces a graph with no interpretation | No usable data |
| Feedback control | Tunes the gain and explains the speed/stability trade-off | Demonstrates speed held under load | Runs the program without explaining open vs. closed loop | Cannot run the final program |

## Accessibility and Inclusion

- **Physical accessibility:** wiring requires fine motor control. Pre-wired
  stations let students with motor impairments complete every coding and
  analysis step. The "pinch the wheel" load test can be done with a pencil
  eraser instead of fingers.
- **Participation equity:** rotate roles between "wiring/hardware" and
  "code/analysis" at the session break so both partners do each.
- **Language access:** the pulse train and the feedback loop both benefit
  from a drawn diagram on the board; the Thonny Plotter output gives a visual
  explanation that does not depend on reading.

## References

- MicroPython Developers. (n.d.). *Writing interrupt handlers*. MicroPython
  documentation. https://docs.micropython.org/en/latest/reference/isr_rules.html
- Texas Instruments. (n.d.). *L293D quadruple half-H driver* [Product page and
  datasheet]. https://www.ti.com/product/L293D
