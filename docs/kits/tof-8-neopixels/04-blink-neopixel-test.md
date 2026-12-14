# Lab 4: Blink a NeoPixel

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Time for color! In this lab, we make the first pixel on the strip
    blink red. One red blink proves the strip's power, ground, and data
    wires are all connected.

A **NeoPixel** is a tiny light with red, green, and blue LEDs inside it,
plus a little chip that listens for color commands. Our strip has 8 of
them in a row, all controlled through a single data wire on GP0.

## What You Need

- The NeoPixel strip wired to the Pico (see the
  [wiring table](index.md#neopixel-strip))

## What You'll Learn

- How to set up a NeoPixel strip in MicroPython
- How **RGB color values** describe a color with three numbers
- Why nothing changes on the strip until you call `write()`

## Step-by-Step

### Step 1: Run the Program

Open `04-blink-neopixel-test.py` and press **Run**. The first pixel,
the one closest to where the data wire comes in, blinks red: on for
half a second, then off for half a second.

### Step 2: Set Up the Strip

```python
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
```

This line creates a `strip` object for 8 pixels on GP0. The pixels are
numbered from **0 to 7**, so `strip[0]` is the first pixel and
`strip[7]` is the last.

### Step 3: Choose a Color

```python
RED = (255, 0, 0)
OFF = (0, 0, 0)
```

Each color is three numbers in a **tuple**: red, green, and blue, in
that order. Each number goes from 0 (off) to 255 (full power). So
`(255, 0, 0)` means full red with no green and no blue.

### Step 4: Set It, Then Write It

```python
strip[0] = RED
strip.write()   # nothing changes on the strip until write()
sleep(0.5)
```

Setting `strip[0]` only changes the color in the Pico's memory. The
`write()` command sends all 8 colors down the data wire at once.

!!! mascot-tip "Forgot write()? Nothing happens!"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    If your pixels don't change, look for a missing `strip.write()`. I
    keep all my colors in memory until you tell me to send them. That
    way the whole strip changes at the same instant.

## Try It Yourself

- Change `RED` to `(0, 0, 255)`. What color do you see now?
- Make pixel 7 blink instead of pixel 0.
- Mix your own color. What do `(255, 255, 0)` and `(255, 0, 255)` look
  like?

## Check Your Understanding

1. What three colors of LED are inside each NeoPixel?
2. Which pixel is `strip[0]`, and which is the last pixel?
3. What does `(0, 255, 0)` look like?
4. What happens if you set `strip[0] = RED` but never call `write()`?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/04-blink-neopixel-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/04-blink-neopixel-test.py).

!!! mascot-celebration "Your first NeoPixel!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    One blinking red pixel means the whole strip is wired correctly. You
    now know the set-then-write pattern that every light show in this kit
    uses!
