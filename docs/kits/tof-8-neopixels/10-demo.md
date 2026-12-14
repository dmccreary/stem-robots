# Lab 10: The Hands-Free Demo

!!! mascot-welcome "Welcome to the final lab, makers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Let's show off everything we built! This demo runs all eight modes
    by itself, one after another. No buttons needed. Just wave as the
    light shows go by.

The demo shows each mode for about 5 seconds. At the start of each
mode, one white pixel lights up for a second to show the mode number.
After mode 7, it starts again at mode 0.

## What You Need

- The same kit as Lab 9: the calibrated sensor and the strip

## What You'll Learn

- How to change modes with a **timer** instead of a button
- How to measure how long something has been running with `ticks_diff()`
- How to make a program start by itself when the Pico gets power

## Step-by-Step

### Step 1: Run the Demo

Open `10-demo.py` and press **Run**. The console prints each mode as
it starts:

```text
Mode 0 Moving dot
Mode 1 Color change
Mode 2 Rainbow glow
```

When we tested it, a new mode started every 6 seconds: 1 second of the
white mode-number pixel, then 5 seconds of the mode itself.

### Step 2: How Long Has This Mode Been Running?

```python
time_in_mode = ticks_diff(now, mode_start)

if time_in_mode >= MODE_NUMBER_MS + MODE_SECONDS * 1000:
    mode = (mode + 1) % len(MODES)
    mode_start = now
```

`mode_start` remembers the moment the mode began. `ticks_diff()`
subtracts that moment from now, which tells us how many milliseconds
the mode has been running. When the time is up, we move to the next
mode and start the clock again.

### Step 3: Show the Number, Then the Mode

```python
if time_in_mode < MODE_NUMBER_MS:
    show_mode_number(mode)
else:
    name, draw_mode = MODES[mode]
    draw_mode(closeness, now)
```

For the first second of each mode, the program shows the white
mode-number pixel. After that, it draws the mode itself.

!!! mascot-thinking "Same modes, new boss"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    The eight mode functions are exactly the same as in Lab 9. Only the
    part that picks the mode changed: a clock instead of a button. That's
    the power of writing each mode as its own function!

### Step 4: Start Without a Computer

When the Pico gets power, it looks for a file called `main.py` and runs
it by itself. `upload-code.sh` puts this kit's `main.py` on the Pico, and
it has just one line of code:

```python
exec(open("10-demo.py").read())
```

That line reads `10-demo.py` and runs it, just as if its code were in
`main.py`. So the demo's code lives in one file, and there is only one
copy to change.

Unplug the Pico from your computer and plug it into any USB power
supply, like a phone charger. The demo starts all by itself! For a
calmer display that waits until someone waves, see
[Lab 11: The Table Display](11-table-display.md).

!!! mascot-tip "Copy new modes into every file"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    `10-demo.py` and `11-table-display.py` each keep their own copy of
    the eight modes, so each can run without `09-mode.py`. If you invented a new
    mode in Lab 9, copy its function into both and add it to `MODES`.

## Try It Yourself

- Change `MODE_SECONDS = 5` to `10`. Does a longer show feel better?
- Skip the white mode-number pixel by setting `MODE_NUMBER_MS = 0`.
  Which do you like better?
- Make the demo pick a random mode each time instead of the next one.
  Hint: `random.randint(0, len(MODES) - 1)`.

## Check Your Understanding

1. What does `ticks_diff(now, mode_start)` tell the program?
2. What changed between Lab 9 and Lab 10, and what stayed the same?
3. What file does the Pico run by itself when it gets power?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/10-demo.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/10-demo.py).

!!! mascot-celebration "You finished the kit!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Double thumbs-up! You tested every part, calibrated a real sensor,
    and built eight light shows that run on their own. You built this.
    YOU made the light dance. That's engineering!
