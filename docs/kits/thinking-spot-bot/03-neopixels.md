# Lab 3: Light Up the NeoPixels

Next to the blue lights are two special lights called **NeoPixels**. Each
one can glow in any color you can name. In this lab, we mix colors from
red, green, and blue, and learn how the robot uses color to show what
it's doing.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    My NeoPixels are like my mood lights. Green means I'm driving, purple
    means I'm backing up, and red means I'm turning. Let's learn to paint
    with them!

## What You Need

- Your robot, plugged into your computer

## What You'll Learn

- How every color is a mix of **red, green, and blue** light
- How to set each NeoPixel's color and then show it with `write()`
- How to make colors dimmer

## Step 1: Two Lights, Two Colors

A NeoPixel color is three numbers in parentheses: how much **red**, how
much **green**, and how much **blue**, each from 0 to 255. A group of
numbers like this is called a **tuple**. Run this program:

```python
from machine import Pin
from neopixel import NeoPixel
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)
strip[0] = (50, 0, 0)    # first NeoPixel: red
strip[1] = (0, 50, 0)    # second NeoPixel: green
strip.write()            # send the colors to the lights
```

One light turns red and the other turns green. The robot's two NeoPixels
are numbered 0 and 1, just like the items in a list.

!!! mascot-tip "Nothing happens until write()"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Setting `strip[0]` only saves the color in my memory. The lights don't
    change until you call `strip.write()`. That way, all my lights change
    at the same moment.

## Step 2: Mix Your Own Colors

Red and green light together make yellow. Red and blue make purple. This
program steps through a list of colors, once every half second:

```python
from machine import Pin
from neopixel import NeoPixel
from utime import sleep
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)
colors = [(50, 0, 0), (50, 30, 0), (0, 50, 0), (0, 0, 50), (30, 0, 50)]

while True:
    for color in colors:
        strip.fill(color)    # the same color on every NeoPixel
        strip.write()
        sleep(0.5)
```

You'll see red, yellow, green, blue, and purple. `fill()` sets every
light at once, which is quicker than setting them one by one.

## Step 3: Turn Down the Brightness

A full-power NeoPixel, `(255, 255, 255)`, is very bright, and it uses a
lot of battery. The robot's programs keep every color at about 40% of
full power. This function does the math. It scales each part of a color
down by `BRIGHTNESS` out of 255:

```python
from machine import Pin
from neopixel import NeoPixel
import config

BRIGHTNESS = 100     # 1 (very dim) to 255 (full power)

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)

def dim(color):
    red, green, blue = color
    return (red * BRIGHTNESS // 255,
            green * BRIGHTNESS // 255,
            blue * BRIGHTNESS // 255)

strip.fill(dim((255, 150, 0)))    # yellow, at 100 out of 255
strip.write()
```

The `//` sign divides and drops the decimal part, so every number stays a
whole number. NeoPixels only understand whole numbers.

!!! mascot-thinking "Colors that mean something"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    A color can be a message. When I'm driving, I glow green. Backing up
    is purple, turning is red or blue, and yellow means I've stopped. What
    color would YOU pick for "I'm waiting for a wave"?

## Try It Yourself

- Make orange, pink, and white. What numbers did you use?
- Make the two NeoPixels blink back and forth: one red while the other
  is off, then swap.
- Change `BRIGHTNESS` to 10. Can you still see the color?

## What's Happening Under the Hood

Each NeoPixel holds three tiny LEDs, one red, one green, and one blue,
packed so close together that your eye blends them into one color. A
small chip inside listens to the robot's pin and sets each LED's
brightness.

The two NeoPixels share a single pin. The robot sends all the colors down
that pin in a row, and each NeoPixel keeps the first color it hears and
passes the rest along. That's why one pin can control a whole strip of
lights. MicroPython's built-in `neopixel` module does all of this for us.

## Check Your Understanding

1. What three numbers make up a NeoPixel color?
2. What happens if you set `strip[0]` but forget to call `strip.write()`?
3. What color does `(0, 50, 50)` make?

## Full Code

The kit's rainbow program, which fades smoothly through every color, is
[`color-wheel.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/color-wheel.py).

!!! mascot-celebration "What a light show!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You can mix any color from red, green, and blue, and you know how to
    keep it from blinding everyone. Next, let's give me a voice!
