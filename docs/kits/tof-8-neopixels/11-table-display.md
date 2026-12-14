# Lab 11: The Table Display

!!! mascot-welcome "Welcome to Lab 11, makers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Our kit is going on display! It will sit on a table with the sensor
    facing up, waiting for people to wave at it. Let's look at how one
    program can be calm when nobody's around and exciting the moment a
    hand shows up.

The kit's own `main.py` runs the Lab 10 demo every time the Pico gets
power. That's great for a short show. But a kit that sits on a table all
day, next to the same volunteers, needs something calmer. This lab's
program, `11-table-display.py`, is that calmer display.

## What You Need

- The whole kit, uploaded with `upload-code.sh` and calibrated in Lab 7
- A USB power supply, or your computer

## What You'll Learn

- What a **state machine** is and why it fits a display like this
- How to design a display that gets attention without being annoying
- How one button can do two jobs: a short press and a long press

## Step-by-Step

### Step 1: Watch It Wait

Run `11-table-display.py` and leave the sensor alone. The strip shows a dim
rainbow that slowly breathes, brighter and dimmer, about every 6
seconds. Every 20 seconds, one white dot sweeps from pixel 7 toward
pixel 0, like it's saying "wave here!"

### Step 2: Wave at It

Hold your hand over the sensor, within about 50 cm. The strip jumps
straight into one of the eight modes from Lab 9. Take your hand away
and wait. After 10 seconds, the strip fades out and starts breathing
again. Wave again, and you get the *next* mode.

### Step 3: Meet the State Machine

A **state** is what a program is doing right now. This program has
just two states, and it is always in exactly one of them:

| State | What the strip shows | What makes it change |
|---|---|---|
| WAITING | A dim, breathing rainbow and a "wave here" sweep | A hand shows up in 2 readings in a row, or someone presses a button |
| PLAYING | One of the eight modes, at normal brightness | No hand for 10 seconds |

A program built around states and the rules for changing between them
is called a **state machine**. Here is the rule that wakes the display
up:

```python
if state == WAITING and hand_readings >= WAKE_READINGS:
    state = PLAYING
    mode = (mode + 1) % len(MODES)   # each new visitor gets the next mode
```

The program counts how many readings in a row have seen a hand. Waiting
for 2 in a row means one glitchy reading can't wake the display up.

!!! mascot-thinking "Why not just run the demo all day?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Lab 10's demo flashes through bright modes forever, even with nobody
    watching. That's fun for a minute. But imagine sitting next to it
    for three hours! A calm waiting state saves the exciting part for
    the moment someone actually waves.

### Step 4: Calm Enough to Sit Next To

Here is how the waiting animation gets attention without being annoying:

- **It's dim.** The breathing goes between 2% and 10% power, and
  playing modes use 50%.
- **It's slow.** One breath takes 6 seconds. Slow changes catch your
  eye from across a room but don't flicker in the corner of your eye.
- **The sweep is rare.** The "wave here" dot shows up only once every
  20 seconds.

```python
breath = 0.5 - 0.5 * cos(2 * pi * (waiting_ms % BREATH_MS) / BREATH_MS)  # 0 -> 1 -> 0
level = BREATH_LOW + (BREATH_HIGH - BREATH_LOW) * breath
```

The cosine wave goes smoothly from 0 up to 1 and back down. So the
brightness rises and falls gently instead of jumping.

### Step 5: Quiet Mode for Volunteers

Hold either button for **2 seconds** to turn quiet mode on. The waiting
animation stops, and only one dim blue pixel glows. The display still
plays when a hand comes by. Hold a button for 2 seconds again to turn
quiet mode off.

So a short press changes the mode, and a long press switches quiet
mode. How can the program tell them apart? It waits. A short press
only counts when the button comes back *up*, because until then the
program can't know whether you'll keep holding it.

!!! mascot-tip "One red pixel means check the sensor"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    If the strip shows one steady red pixel at power-up, I couldn't find
    the distance sensor. Plug me into a computer and run Lab 2's probe.
    It will tell you exactly which wire to check.

### Step 6: Make It Start by Itself

To run the table display whenever the Pico gets power, copy it onto the
Pico as `main.py`:

```bash
mpremote cp 11-table-display.py :main.py
```

Running `./upload-code.sh` later puts the kit's own `main.py` back, and
the demo starts at power-up again.

## Try It Yourself

- Change `IDLE_SECONDS = 10` to `5`. Is 5 seconds long enough for a
  visitor who looks away for a moment?
- Make the breathing slower or faster by changing `BREATH_MS`.
- Change `QUIET_COLOR` to a dim green, like `(0, 6, 0)`.

## Check Your Understanding

1. What are the two states in this program, and what makes it switch
   between them?
2. Why does the program wait for a hand in 2 readings in a row before
   waking up?
3. Name two choices that keep the waiting animation from being
   annoying.
4. Why does a short press only count when the button comes back up?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/11-table-display.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/11-table-display.py).

!!! mascot-celebration "Your kit is ready for the public!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You built a state machine that waits patiently, wakes up for every
    visitor, and stays polite to the people sitting next to it. That's
    real product design, engineers!
