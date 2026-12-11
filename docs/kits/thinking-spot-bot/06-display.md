# Lab 6: Draw on the Screen

The robot's face is a small **OLED** screen, 128 dots wide and 64 dots
tall. In this lab, we write words on it, draw a bar that grows and
shrinks with the distance sensor, and show The Thinking Spot logo.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    My screen is how I tell you what I'm thinking. By the end of this lab,
    I'll be showing you how far away your hand is, as a moving bar!

## What You Need

- Your robot, plugged into your computer

## What You'll Learn

- How the screen is a grid of tiny dots called **pixels**
- How to place text with **x** and **y**
- Why we draw everything first and then call `show()`

## Step 1: Say Hello

The function `config.init_display()` starts the screen for us, using the
pin numbers stored in `config.py`. Then we draw:

```python
import config

oled = config.init_display()     # start the screen
oled.fill(0)                     # clear it: every pixel off
oled.text('Hello, maker!', 0, 0)
oled.text('I am a', 0, 20)
oled.text('Thinking Spot', 0, 32)
oled.text('Bot!', 0, 44)
oled.show()                      # send the picture to the screen
```

Here's what the screen shows:

![The OLED screen showing Hello, maker! I am a Thinking Spot Bot!](img/hello-maker.png)
*The Step 1 program on the robot's screen.*

Each letter is 8 pixels wide and 8 pixels tall, so one line fits 16
letters. The two numbers after the words are **x** and **y**. They tell
the screen where the top-left corner of the text goes.

!!! mascot-thinking "Counting from the corner"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    On my screen, x counts pixels from the *left* edge and y counts pixels
    down from the *top*. So (0, 0) is the top-left corner, and (127, 63)
    is the bottom-right. Yes, y goes *down*. Most computer screens work
    that way!

## Step 2: A Distance Bar

Let's connect the screen to the distance sensor from Lab 5. This program
shows the distance in centimeters, and draws a bar that grows 4 pixels
for every centimeter:

```python
from machine import Pin, I2C
from utime import sleep
import VL53L0X
import config

oled = config.init_display()
i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()

while True:
    cm = (tof.read() - config.TOF_ZERO_DISTANCE) // 10
    oled.fill(0)
    oled.text(str(cm) + ' cm', 0, 0)
    oled.fill_rect(0, 20, cm * 4, 12, 1)    # x, y, width, height, color
    oled.show()
    sleep(0.05)
```

Move your hand in front of the sensor and watch the bar follow it:

![The OLED screen showing 15 cm and a bar 60 pixels long](img/distance-bar.png)
*A hand 15 cm away makes a bar 60 pixels long.*

`fill_rect()` draws a filled rectangle. If nothing is in range, the
number gets huge and the bar runs right off the screen. That's fine:
the screen just shows the part that fits.

!!! mascot-tip "Draw first, then show"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Every drawing command changes a picture in my memory, not the real
    screen. `show()` sends the whole picture at once. If we sent each
    piece as we drew it, you'd see the screen flicker as it built up!

## Step 3: Show the Logo

The Thinking Spot logo is stored as a picture in `logo.py`. Its
`draw()` function puts the picture on the right half of the screen and
the name on the left:

```python
import config
import logo

oled = config.init_display()
oled.fill(0)
logo.draw(oled)
oled.text('Hi!', 0, 44)    # the bottom-left corner is free
oled.show()
```

![The OLED screen showing The Thinking Spot logo on the right and the words The Thinking Spot Hi! on the left](img/logo-hi.png)
*The logo is a 64 by 64 pixel picture of a tree growing out of a book.*

The robot's main program uses this same `draw()` function for its
waiting screen, and writes the distance in that free corner.

## Try It Yourself

- Write your own name in the middle of the screen. Where should x be so
  it's centered?
- Draw a box around the edge of the screen with
  `oled.rect(0, 0, 128, 64, 1)`.
- In Step 2, make the bar shrink as your hand gets *closer*, like a
  warning bar. (Hint: try `128 - cm * 4` for the width.)

## What's Happening Under the Hood

Each pixel is one tiny light that is either on or off. The board keeps a
copy of all 8,192 pixels in its memory, packed 8 pixels to a byte, so
the whole screen fits in just 1,024 bytes.

`show()` sends those 1,024 bytes to the screen over **SPI**, a fast
connection that uses separate wires for the clock, the data, and a few
control signals. Sending the whole screen takes about 2.5 thousandths
of a second. That's fast enough to redraw it hundreds of times a second.

## Check Your Understanding

1. What do the x and y numbers in `oled.text('Hi', 10, 20)` mean?
2. Why do we call `oled.fill(0)` before drawing a new picture?
3. What would you see if you forgot `oled.show()`?

## Full Code

The kit's display programs are
[`display-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/display-test.py)
and
[`display-thinking-spot-logo-64x64.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/display-thinking-spot-logo-64x64.py).
The logo picture is in
[`logo.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/logo.py).

!!! mascot-celebration "Look at my face!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You drew words, a live distance bar, and a logo. You even connected a
    sensor to a screen! Now we have every piece we need. Next, let's put
    them all together!
