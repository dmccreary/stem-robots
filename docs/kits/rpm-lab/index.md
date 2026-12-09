# RPM Lab

How fast is your motor really spinning? In this lab, you measure motor speed
with a real sensor and then write a program that holds a speed steady on its
own.

!!! mascot-welcome "Welcome, engineers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Today we turn a spinning wheel into numbers. We'll count pulses from an IR sensor, turn them into RPM, and then build a feedback loop that fights back when you slow the wheel down. Computational thinking is YOUR superpower — let's activate it!

## Summary

In this lab, we build a motor speed tester on a breadboard. A Raspberry Pi
Pico drives one geared hobby motor through an L293D motor driver chip, and a
knob called a potentiometer sets the speed. An IR sensor watches a disc
with 20 slots and blinks on and off as each slot passes. We count those blinks to calculate RPM,
which means revolutions per minute. By the end, the knob sets a target speed,
our program adjusts the motor power by itself to hit that target, and a round
display shows the speed like a speedometer.

## Concepts Covered

This lab covers the following concepts from the learning graph:

1. PWM Duty Cycle
2. Motor Speed Control
3. GPIO Interrupt Setup
4. Button Debouncing
5. Encoder Motor Feedback
6. Feedback Loop
7. Closed-Loop Feedback
8. KeyboardInterrupt Handling
9. SPI Display Mode

## Prerequisites

This lab builds on concepts from:

- [Chapter 4: Control Flow, Functions, and Exception Handling](../../chapters/04-control-flow-functions/index.md) — loops, functions, and `try`/`finally`
- [Chapter 7: PWM, Motor Speed Control, and Actuators](../../chapters/07-pwm-motor-speed-actuators/index.md) — PWM, duty cycle, and H-bridges
- [Chapter 8: Sensors and Data Input](../../chapters/08-sensors-data-input/index.md) — digital and analog inputs
- [Chapter 9: Display Systems and Output](../../chapters/09-display-systems-output/index.md) — drawing text and shapes on a display

## Parts List

| Part | Qty | Notes |
|---|---|---|
| Raspberry Pi Pico (or Pico W) | 1 | With MicroPython installed |
| Solderless breadboard | 1 | Half-size or larger |
| L293D motor driver chip | 1 | 16-pin chip; the "D" version has built-in protection diodes |
| Geared hobby motor with wheel | 1 | Reused from a 2WD smart car chassis kit |
| Slotted IR speed sensor module | 1 | U-shaped sensor with a digital output |
| 20-slot encoder disc | 1 | The black slotted disc that comes with 2WD smart car kits |
| 10K potentiometer | 1 | Sets the motor speed |
| 1.28" round GC9A01 display | 1 | 240x240 color "smartwatch" screen, SPI |
| Motor battery pack, 6V to 12V | 1 | Powers the motor only; pick the motor's rated voltage plus about 2V |
| Electrolytic capacitor, 100-470 µF, 16V or more | 1 | Smooths the motor supply (C1) |
| Ceramic capacitor, 0.1 µF | 1 | Across the motor's two terminals to cut noise (C2) |
| Jumper wires | about 15 | Male-to-male for the breadboard |

## Wiring

Every pin number lives in `config.py`. If you wire to a different pin, change
it there, and every lesson follows along.

This schematic shows the fewest wires the L293D needs to drive the one motor.
The motor gets its own battery pack: the motor's starting current is too
much for the Pico's USB power and can freeze the Pico. The L293D loses about
2V inside the chip, so choose a pack about 2V above the motor's rated
voltage. A 4xAA pack (6V) is a good start for a 3-6V yellow "TT" gear motor;
a 12V pack suits a 12V motor. Don't put 12V on a 3-6V motor at full power,
because it will run hot and wear out quickly.

![L293D wiring for one motor on the right-side channel: GP16 to IN4, EN3,4 and VCC1 to the Pico 5V, a separate motor battery pack on VCC2 with its minus on the shared GND rail, IN3 and pins 12 and 13 to GND, motor across OUT3 and OUT4](l293d-single-motor-schematic.svg)

| Part | Part pin | Pico pin |
|---|---|---|
| L293D | 16 (logic power) | VBUS 5V (pin 40) |
| L293D | 15 (IN4) | GP16 (pin 21, lower-right corner) |
| L293D | 14 (OUT4) | Motor wire A |
| L293D | 13, 12 (GND) | GND |
| L293D | 11 (OUT3) | Motor wire B |
| L293D | 10 (IN3) | GND |
| L293D | 9 (EN3,4) | VBUS 5V (pin 40) |
| L293D | 8 (motor power) | Motor battery pack + only, plus C1's + leg |
| Battery pack | − (minus) | GND rail, shared with the Pico GND |
| C1 (100-470 µF) | + leg / stripe leg | L293D pin 8 / GND |
| C2 (0.1 µF) | both legs | Across the motor's two terminals |
| IR sensor | VCC | 3V3 OUT (pin 36) |
| IR sensor | GND | GND |
| IR sensor | DO / OUT | GP0 (pin 1) |
| Potentiometer | outer leg | 3V3 OUT (pin 36) |
| Potentiometer | middle leg | GP26 / ADC0 (pin 31) |
| Potentiometer | other outer leg | GND |
| Display | VCC | 3V3 OUT (pin 36) |
| Display | GND | GND |
| Display | SCL / CLK | GP2 (pin 4) |
| Display | SDA / MOSI | GP3 (pin 5) |
| Display | DC | GP4 (pin 6) |
| Display | CS | GP5 (pin 7) |
| Display | RST | GP6 (pin 9) |

!!! mascot-warning "Power the sensor from 3.3V"
    ![Sparky with a warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    The L293D needs 5V, but the IR sensor must use 3.3V. If the sensor runs on 5V, its signal can push 5V into GP0 and damage the Pico.

## Getting the Code

All the code for this lab is in the
[`src/kits/rpm-lab`](https://github.com/dmccreary/stem-robots/tree/main/src/kits/rpm-lab)
folder. Run `./upload-code.sh` from that folder to copy the display driver,
`config.py`, and every lesson onto your Pico in one step. Then open any lesson in Thonny and press
F5 to run it.

The script also copies a `main.py` file. That puts the kit in **demo mode**:
every time the Pico gets power, it runs the Step 10 program. Turn the pot and
the motor speeds up, while the display shows the power and the RPM. To run
your own lesson, press Stop in Thonny first. The demo stops the motor and
clears the screen, and then the Pico is ready for you.

## Step 1: Check Your Wiring

The first program checks every part before the motor ever spins. Run
`01-probe.py` and turn the wheel slowly by hand. Each time the sensor changes,
the Pico prints a line and its onboard LED blinks.

```python
state = sensor.value()
if state != last_state:          # the sensor flipped 0 <-> 1
    changes += 1
    led.value(state)             # LED follows the sensor
    print("sensor =", state, " changes =", changes)
    last_state = state
```

This code compares the sensor's value to its last value and only prints when
they differ. Now twist the pot and watch its reading change from near 0 to
near 65535.

## Step 2: Spin the Motor

Run `02-motor-test.py`. The motor runs at half speed setting, then its top
setting, then stops. The L293D is a motor driver chip. The Pico's pin can only supply a tiny
current, so the L293D uses that signal to switch the much bigger current the
motor needs. Our motor only spins one way, so we use just one of its inputs.

```python
motor = PWM(Pin(config.MOTOR_PIN), freq=config.MOTOR_PWM_FREQUENCY)
motor.duty_u16(HALF_POWER)   # on for half of every PWM cycle
time.sleep(2)
```

We set up PWM on GP16 and send half power to the motor for two seconds. If
the motor doesn't move, check the wire from GP16 to L293D pin 15 and make sure
pin 10 is on GND.

"Top setting" is `MAX_POWER_LEVEL` in `config.py`. Every lesson treats it as
100% and never goes higher. Our kit sets it to half of true full power,
because a small gear motor on a 12V battery pack gets hot above that.

!!! mascot-warning "If the Pico freezes when the motor starts"
    ![Sparky with a warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    A motor pulls a big burst of current when it starts. If the motor shares the Pico's USB power, that burst can drop the voltage and freeze the Pico. That's why the motor gets its own battery pack. If the motor only buzzes, its battery is too weak: the L293D loses about 2V, so pick a pack about 2V above the motor's rated voltage.

## Step 3: Control Speed with a Knob

Run `03-pot-speed.py` and turn the knob. The pot gives a number from 0 to
65535, and we scale it to a PWM duty cycle, which is how much of each moment
the motor gets power.

```python
def pot_to_duty(reading):
    if reading < config.POT_DEAD_ZONE:
        return 0                 # bottom of the dial means "off"
    return reading * config.MAX_POWER_LEVEL // 65535
```

This function turns a knob position into a motor power level. The dead zone
makes sure the motor really stops when the knob is all the way down.

!!! mascot-thinking "Why won't it start at low power?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Turn the knob up slowly from zero. The motor stays still for a while, then suddenly starts. A motor needs a minimum push to beat friction in its gears. What does that tell you about using power to set speed?

## Step 4: Count Pulses with an Interrupt

Checking a pin over and over in a loop is called polling. It can miss fast
pulses. An interrupt asks the Pico to run a small function the instant the
pin changes, no matter what else the program is doing.

```python
def on_pulse(pin):
    global pulse_count, last_pulse_us
    now = time.ticks_us()
    if time.ticks_diff(now, last_pulse_us) > config.DEBOUNCE_US:
        pulse_count += 1         # count one pulse
    last_pulse_us = now          # always remember this edge

sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
```

The last line tells the Pico to call `on_pulse` every time GP0 goes from 0 to
1. The time check is debouncing: it ignores a second edge that comes too soon,
so one pulse never counts twice. `last_pulse_us` is updated on every edge
because the Pico's microsecond clock wraps back to zero about every 18
minutes. A time saved long ago can make `ticks_diff()` come out negative, and
then no pulse would ever count.

Run `04-count-pulses.py`. Turn the wheel exactly one full turn by hand and
read the count. You should see 20, one for each slot in the disc. That number
is `PULSES_PER_REVOLUTION` in `config.py`.

!!! mascot-tip "Keep interrupt handlers tiny"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    An interrupt handler should do one small job and finish fast. Never print or sleep inside one. Count the pulse, then let the main loop do the math.

## Step 5: Calculate RPM

Now we turn pulses into speed. Count pulses for one second, divide by pulses
per revolution to get turns, then multiply by 60 to get turns per minute.

```python
def pulses_to_rpm(pulses):
    revolutions = pulses / config.PULSES_PER_REVOLUTION
    return revolutions * 60000 / config.SAMPLE_PERIOD_MS
```

With a one-second sample, `60000 / 1000` is 60, so we multiply turns by 60.
Run `05-measure-rpm.py`, open **View > Plotter** in Thonny, and turn the knob.
You'll see the power line and the RPM line move together.

## Step 6: Run an Experiment

Run `06-rpm-vs-power.py`. The program sets the power to 0%, 10%, 20%, and so
on up to 100%. At each step, it waits for the motor to settle and measures
the RPM. It prints one row of data per step.

```python
for percent in range(0, 101, STEP_PERCENT):
    motor.duty_u16(config.MAX_POWER_LEVEL * percent // 100)
    time.sleep_ms(SETTLE_MS)
    print("%d,%d" % (percent, round(measure_rpm())))
```

Copy the rows into a spreadsheet and make a line chart. Find the lowest power
that turns the wheel. Is the line straight, or does it bend near the top?

## Step 7: Hold a Target Speed

So far, the knob set the power. Pinch the wheel gently while running
`05-measure-rpm.py`, and the RPM drops. That is open-loop control: the program
never checks whether the speed is right.

Now run `07-hold-target-rpm.py`. The knob sets a target RPM instead. Four
times a second, the program measures the real speed and fixes the power.

```python
error = target - actual          # positive means too slow
duty = clamp(int(duty + config.CONTROL_GAIN * error),
             0, config.MAX_POWER_LEVEL)
motor.duty_u16(duty)
```

If the wheel is too slow, the error is positive and power goes up. If it is
too fast, power goes down. This is closed-loop feedback. Pinch the wheel
again and watch the power climb to hold the speed.

!!! mascot-encourage "Tuning takes a few tries"
    ![Sparky cheering you on](../../img/mascot/encouraging.png){ class="mascot-admonition-img" }
    If the speed wobbles up and down, make `CONTROL_GAIN` in `config.py` smaller. If it creeps toward the target too slowly, make it bigger. Every real engineer tunes this by trying, watching, and trying again.

## Step 8: Test the Round Display

Our display is a 1.28-inch round color screen, 240 pixels wide and 240
pixels tall. It talks to the Pico over SPI, a fast way to send data one bit
at a time on a clock signal. Run `08-display-test.py` to check its wiring.

The display never sends data back, but the Pico's SPI hardware still saves a
pin for incoming data, called MISO. If we don't pick one, MicroPython picks
GP16, which is our motor pin, and the motor stops responding. So `config.py`
sets `DISPLAY_MISO_PIN = 20`, a pin nothing else uses.

```python
display = config.init_display()
display.fill(config.BLACK)
display.text(BIG_FONT, "RPM LAB", CENTER - 56, CENTER - 32,
             config.GREEN, config.BLACK)
```

This code starts the display, paints it black, and writes "RPM LAB" in big
green letters. Each big letter is 16 pixels wide, so seven letters take 112
pixels. Starting 56 pixels left of center puts the word in the middle.

## Step 9: Build a Speedometer

Run `09-rpm-gauge.py`. It uses the same feedback loop as Step 7, and it also
draws the speed on the screen. A green arc grows around the edge as the
wheel speeds up, and big numbers show the RPM.

```python
target_steps = int(clamp(rpm / full_scale, 0, 1) * TOTAL_STEPS)
if target_steps > lit_steps:
    for x, y, w, h in SEGMENTS[lit_steps:target_steps]:
        display.fill_rect(x, y, w, h, config.GREEN)
```

The arc has 180 small segments. This code works out how many should be green
and only paints the new ones. Redrawing just the changes keeps the screen fast
enough to update four times a second. Pinch the wheel and watch the arc dip,
then grow back as the program adds power.

!!! mascot-tip "Only redraw what changed"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Clearing the whole screen every time makes it flicker. We draw the gray track once at the start, then paint only the segments that change.

## Step 10: Power and Speed on the Display

Run `10-pot-speed-display.py`. This time the pot sets the motor's power
directly, just like Step 5, with no feedback loop. The display shows both
numbers at once: a yellow arc for power, and big digits for the RPM.

```python
duty = pot_to_duty(pot.read_u16())
motor.duty_u16(duty)
percent = duty * 100 // config.MAX_POWER_LEVEL   # 0-100% of the top setting
```

This code reads the pot, sends that much power to the motor, and turns the
power into a percent for the screen. Turn the dial slowly and watch the RPM
follow the arc. Now pinch the wheel. The power stays the same, so the RPM
just drops. Compare that with Step 9, where the program fought back.

## Key Takeaways

- An IR sensor turns a spinning wheel into on/off pulses we can count.
- An interrupt counts pulses instantly, and debouncing stops double counts.
- RPM = pulses ÷ pulses per revolution × 60, for a one-second sample.
- Setting power is open-loop control; the speed changes when the load changes.
- Measuring speed and fixing the power is closed-loop feedback, which holds a target.
- Redrawing only what changed keeps a display fast and flicker-free.

!!! mascot-celebration "You built a speed controller!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You measured real motor speed, wrote a feedback loop that holds it steady, and built your own speedometer to watch it work. That's the same idea robots use to drive straight lines. Awesome work, engineers!

## References

- [MicroPython `machine.Pin` documentation](https://docs.micropython.org/en/latest/library/machine.Pin.html) — `Pin.irq()` and interrupt triggers
- [MicroPython: Writing interrupt handlers](https://docs.micropython.org/en/latest/reference/isr_rules.html) — rules for safe interrupt code
- [Texas Instruments L293D datasheet](https://www.ti.com/product/L293D) — pinout and power limits
