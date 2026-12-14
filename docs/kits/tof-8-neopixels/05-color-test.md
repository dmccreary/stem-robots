# Lab 5: Test Every Pixel

!!! mascot-welcome "Welcome back, engineer!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    One pixel works. But what about the other seven? In this lab, we
    paint a rainbow across the whole strip, one pixel at a time, so we
    can spot any pixel that isn't working.

This program lights the pixels one by one in rainbow colors and prints
each pixel's number and color. Then it slides the rainbow along the
strip forever.

## What You Need

- The NeoPixel strip, already blinking in Lab 4

## What You'll Learn

- How to store a set of colors in a **list**
- How a `for` loop visits every pixel
- How to find a broken pixel in a chain

## Step-by-Step

### Step 1: Run the Program

Open `05-color-test.py` and press **Run**. Watch the strip as the
console prints:

```text
pixel 0 red
pixel 1 orange
pixel 2 yellow
pixel 3 green
pixel 4 cyan
pixel 5 blue
pixel 6 indigo
pixel 7 violet
```

Each pixel should light in its color. After all 8 are lit, the rainbow
starts to slide.

### Step 2: The Rainbow List

```python
RAINBOW = [
    ("red", (128, 0, 0)),
    ("orange", (128, 32, 0)),
    ("yellow", (128, 96, 0)),
    # ... five more colors
]
```

A **list** holds items in order, and each item here is a name plus a
color. These colors use 128 instead of 255. That's about half power,
which is plenty bright and keeps the strip from pulling too much
current.

### Step 3: Light One Pixel at a Time

```python
for i in range(config.NUMBER_PIXELS):   # i goes 0, 1, 2 ... 7
    name, color = RAINBOW[i]
    strip[i] = color
    strip.write()
    print("pixel", i, name)
    sleep(0.5)
```

The loop runs once for each pixel. Each time, it lights pixel `i` and
waits half a second, so you can see every pixel turn on.

!!! mascot-thinking "Why does one bad pixel turn off the rest?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Each pixel keeps its own color and passes the rest of the data along
    to the next pixel. If pixel 3 is broken, pixels 4 to 7 never get
    their colors either. So the first dark pixel, or the wire just
    before it, is where the problem is.

### Step 4: Watch the Rainbow Slide

When the rainbow slides, every pixel takes a turn at every color. Red
needs the red LED inside a pixel, blue needs the blue one, and so on.
So the slide checks all three LEDs inside every pixel.

## Try It Yourself

- Change `sleep(0.5)` in the sliding loop to `sleep(0.1)`. What
  happens?
- Change the colors in `RAINBOW` to make a list of your favorite colors.

## Check Your Understanding

1. Why do the rainbow colors use 128 instead of 255?
2. If pixels 0, 1, and 2 light up but pixels 3 to 7 stay dark, where
   should you look for the problem?
3. Why does sliding the rainbow test every LED inside every pixel?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/05-color-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/05-color-test.py).

!!! mascot-celebration "All 8 pixels checked!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Every pixel on the strip is tested, and you know how to find a bad
    one. The light side of the kit is ready. Now let's read the sensor!
