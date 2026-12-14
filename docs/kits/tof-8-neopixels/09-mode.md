# Lab 9: Eight Display Modes

!!! mascot-welcome "Welcome back, engineers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    One sensor, one strip, eight completely different light shows! In
    this lab, the buttons switch between modes. Each mode turns your
    hand's distance into light in its own way.

A **mode** is one way for a program to behave. This program has eight
modes. Press **NEXT** to go to the next mode and **PREVIOUS** to go
back. Each time the mode changes, one white pixel shows the mode
number for a moment: pixel 0 means mode 0, and pixel 7 means mode 7.

## What You Need

- The calibrated sensor, the strip, and both buttons

## What You'll Learn

- How one number, called **closeness**, can drive many different
  displays
- How to keep a **list of functions** and pick one with a number
- How the `%` operator makes the modes wrap around
- How `ticks_ms()` keeps animations running at the right speed

## Step-by-Step

### Step 1: Run the Program and Explore

Open `09-mode.py` and press **Run**. Wave your hand over the sensor in
each mode, then press NEXT to move on.

| Mode | Name | What your hand's distance changes |
|---|---|---|
| 0 | Moving dot | where one dot sits on the strip |
| 1 | Color change | the color of the whole strip |
| 2 | Rainbow glow | how bright a rainbow glows |
| 3 | Heat map | how far a green-to-red bar reaches |
| 4 | Closing gap | how close two dots slide to each other |
| 5 | Scanner | how fast a dot bounces back and forth |
| 6 | Sparkle | how many pixels twinkle |
| 7 | Heartbeat | how fast the strip beats |

### Step 2: One Number for Every Mode

Every mode gets your hand's distance as one number called
**closeness**. It is 0.0 when your hand is far away or gone, and 1.0
when you touch the sensor.

```python
return 1.0 - sqrt(distance / MAX_DISTANCE)
```

This is the same square-root scale from Lab 8, flipped around so that
close means a big number. Because every mode uses closeness, each mode
only has to answer one question: how should this number look?

### Step 3: A Mode Is Just a Function

Here is the simplest mode. It colors the whole strip by closeness:

```python
def color_change(closeness, now):
    # red when far, around the rainbow to purple when touching
    strip.fill(dim(color_wheel(closeness * 200), 1.0))
```

`color_wheel()` turns a number from 0 to 255 into a rainbow color, and
`dim()` turns the brightness down to half. All eight modes are
functions that take the same two inputs.

### Step 4: A List of Modes

```python
MODES = [
    ("Moving dot", moving_dot),
    ("Color change", color_change),
    # ... six more modes
]
```

The list holds each mode's name and its function. To draw the current
mode, the program looks it up by number and calls it:

```python
name, draw_mode = MODES[mode]
draw_mode(closeness, now)
```

!!! mascot-thinking "A function inside a list?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    In Python, a function is a value, just like a number or a color.
    You can put it in a list and call it later. That's how one line of
    code can run any of the eight modes!

### Step 5: Wrap Around with %

```python
mode = (mode + change) % len(MODES)
```

`change` is +1 for NEXT and -1 for PREVIOUS. The `%` (modulo) operator
gives the remainder after dividing by 8. So after mode 7 comes
`8 % 8 = 0`, and before mode 0 comes `-1 % 8 = 7`. The modes go around
in a circle.

### Step 6: Animations That Keep Time

The Scanner and Heartbeat modes move on their own, even when your hand
holds still. They use `ticks_ms()`, the number of milliseconds since
the Pico started:

```python
step_ms = int(300 - 270 * closeness)   # 300 ms far, 30 ms touching
if ticks_diff(now, scanner_last_step) >= step_ms:
    scanner_last_step = now
    scanner_pixel += scanner_direction   # move one step
```

The dot only moves when enough time has passed. The closer your hand,
the shorter the wait, and the faster the dot bounces.

!!! mascot-encourage "This is the biggest program yet"
    ![Sparky encouraging](../../img/mascot/encouraging.png){ class="mascot-admonition-img" }
    Don't try to read all eight modes at once. Pick the one you like best,
    find its function, and read just that one. Every mode follows the
    same pattern, so once one makes sense, the rest will too.

## Try It Yourself

- Change `BRIGHTNESS = 0.5` to `0.2`. Is it still easy to see?
- Copy `color_change`, rename it `my_mode`, and change it. Then add
  `("My mode", my_mode)` to the end of `MODES`. You now have nine modes!
- In `heartbeat`, change `50 + 130 * closeness` so the heart beats even
  faster when you touch the sensor.

## Check Your Understanding

1. What does closeness equal when your hand touches the sensor? When
   it's gone?
2. Why can one line, `draw_mode(closeness, now)`, run any of the eight
   modes?
3. What is `-1 % 8`? Why does that help the PREVIOUS button?
4. Why does the Scanner mode check `ticks_diff()` instead of calling
   `sleep()`?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/09-mode.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/09-mode.py).

!!! mascot-celebration "Eight light shows, one sensor!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You built a program with eight modes, a list of functions, and
    animations that keep perfect time. And if you added your own mode,
    you're not just using this kit anymore. You're designing it!
