# Lab 8: Show Distance with Light

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This is where the sensor and the strip finally work together! One
    green pixel will follow your hand: close to the sensor at one end,
    far away at the other.

Each reading turns into one lit pixel. A **green** pixel shows where
your hand is. A **red** pixel at the far end means the sensor sees
nothing in range.

## What You Need

- The sensor calibrated in Lab 7
- The NeoPixel strip

## What You'll Learn

- How to **map** a distance onto 8 pixels
- What a **non-linear scale** is and why it helps here
- How to use the saved zero point

## Step-by-Step

### Step 1: Run the Program

Open `08-display-dist-test.py` and press **Run**. First the program
prints which distances each pixel covers:

```text
Zero point from calibration.json: 26 mm
Pixel  Distance
  0      0 to   7 mm
  1      7 to  31 mm
  2     31 to  70 mm
  3     70 to 125 mm
  4    125 to 195 mm
  5    195 to 281 mm
  6    281 to 382 mm
  7    382 to 500 mm
```

Now touch the sensor and slowly raise your hand. The green pixel walks
from pixel 0 toward pixel 7. Take your hand away, and pixel 7 turns red.

### Step 2: Take Away the Zero Point

```python
raw = tof.read()
distance = raw - zero_distance   # millimeters from the sensor's face
if distance < 0:
    distance = 0
```

With a zero point of 26, a raw reading of 26 becomes 0 mm. A raw
reading a little under 26 would give a negative number, so we round
it up to 0.

### Step 3: Why Not Equal Steps?

Our range is 0 to 500 mm. Splitting it into 8 equal steps would give
each pixel 62 mm. But close to the sensor, your hand makes small,
careful moves. With 62 mm steps, the dot would hardly move at all.

So we use a **non-linear scale**, where the steps are not all the same
size. Look at the table again: pixel 1 covers only 24 mm, but pixel 7
covers 118 mm. The steps are small near the sensor and big far away.

```python
pixel = int(NUMBER_PIXELS * sqrt(distance / MAX_DISTANCE))
```

Here's how it works. `distance / MAX_DISTANCE` gives a number from 0 to
1. The **square root** (`sqrt`) stretches out the small numbers. Then
multiplying by 8 and cutting off the decimals with `int()` gives a pixel
from 0 to 7.

!!! mascot-thinking "Try the math yourself"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    A hand at 125 mm: 125 ÷ 500 = 0.25. The square root of 0.25 is 0.5.
    And 8 × 0.5 = 4, so pixel 4 lights up. That's halfway along the
    strip, but only a quarter of the way to 500 mm!

### Step 4: Green for a Hand, Red for Nothing

```python
if raw == 0 or raw >= config.TOF_NO_TARGET or distance > MAX_DISTANCE:
    strip[NUMBER_PIXELS - 1] = RED
else:
    pixel = distance_to_pixel(distance)
    strip[pixel] = GREEN
```

A raw 0 (the glitch from Lab 6), about 8190 (nothing there), or
anything past 500 mm all count as "nothing in range."

## Try It Yourself

- Change `TOF_MAX_DISTANCE` in `config.py` to 300. Run the program. How
  does the scale change?
- Try a linear scale: replace `sqrt(distance / MAX_DISTANCE)` with
  `distance / MAX_DISTANCE`. Which one feels better to use?

## Check Your Understanding

1. Why does the program subtract the zero point from every reading?
2. What is a non-linear scale?
3. Using the formula, which pixel lights up for a hand at 500 mm? Why
   does the program have to fix that answer?
4. What three kinds of readings turn pixel 7 red?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/08-display-dist-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/08-display-dist-test.py).

!!! mascot-celebration "Your hand controls the light!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You turned a beam of light into a number, the number into a pixel,
    and the pixel into a display. That's a complete sensor-to-output
    system, and you built it!
