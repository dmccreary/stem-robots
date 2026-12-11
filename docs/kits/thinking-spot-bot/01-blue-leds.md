# Lab 1: Blink the Blue Lights

The board on your robot has a row of tiny blue lights. In this lab, we
turn them on and off with code, then make a light chase back and forth
like a race car's lights.

!!! mascot-welcome "Welcome, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Blinking a light is every robot builder's first program. It proves the
    robot is alive and listening to your code. Let's make me blink!

## What You Need

- Your Thinking Spot Bot, plugged into your computer
- Thonny, connected to the robot (you see the `>>>` prompt)

## What You'll Learn

- How to make a pin an **output**, a pin your code can switch on and off
- How to keep a group of lights in a **list**
- Why some of the board's blue lights are off-limits

## Step 1: Blink One Light

Each blue light is called an **LED**, short for light-emitting diode. An
LED sits next to many of the board's pins and lights up whenever that pin
is turned on. Click **File → New** in Thonny, type this program, and click
the green **Run** button:

```python
from machine import Pin
from utime import sleep
import config

# the first free blue LED, as an output pin
led = Pin(config.BLUE_LED_PINS[0], Pin.OUT)

while True:
    led.on()
    sleep(0.5)    # wait half a second
    led.off()
    sleep(0.5)
```

This program turns the light on, waits half a second, turns it off, waits
again, and repeats forever. Click the red **Stop** button to end it.

`config.BLUE_LED_PINS` is a list of five pin numbers stored in
`config.py`. The `[0]` picks the first one. Try `[1]`, `[2]`, `[3]`, and
`[4]` to find each light on the board.

!!! mascot-thinking "Why only five?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    My board has 13 blue LEDs, but most of their pins are busy. The screen
    uses pins 0 to 5, and the distance sensor uses pins 16 and 17. If you
    turned one of those pins into an LED, my screen or sensor would stop
    working. That's why `config.py` lists only the five free ones.

## Step 2: Light Them All

To control all five lights, we put five pins in a list. Then a `for` loop
can visit each one in turn:

```python
from machine import Pin
from utime import sleep
import config

leds = []
for pin_number in config.BLUE_LED_PINS:
    leds.append(Pin(pin_number, Pin.OUT))

while True:
    for led in leds:     # visit each light in order
        led.on()
        sleep(0.1)
        led.off()
```

The first loop builds the list of five LEDs. The second loop lights each
one for a tenth of a second, so a single light seems to run down the row.

## Step 3: Make It Bounce

A real "chase" light runs to the end and comes back. We can run the list
backward with `reversed()`. We also add a `try` and `finally`, so all the
lights turn off when you click **Stop**:

```python
from machine import Pin
from utime import sleep
import config

leds = []
for pin_number in config.BLUE_LED_PINS:
    leds.append(Pin(pin_number, Pin.OUT))

def flash(led):
    led.on()
    sleep(0.1)
    led.off()

try:
    while True:
        for led in leds:            # run up the row
            flash(led)
        for led in reversed(leds):  # and back down
            flash(led)
finally:
    for led in leds:
        led.off()                   # all off when we stop
```

Clicking **Stop** interrupts the program. Python then runs the `finally`
part on the way out, so no light gets stuck on.

!!! mascot-tip "Clean up on the way out"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Every program on this robot ends with a `finally` that switches things
    off. It matters even more in Lab 2, where the thing left on would be a
    spinning wheel!

## Try It Yourself

- Make the chase faster, then slower. Which number do you change?
- Light all five LEDs at once, then turn them all off, like a camera flash.
- The light flashes twice at each end of the row. Can you fix that? (Hint:
  look up how `leds[1:]` and `leds[:-1]` work.)

## What's Happening Under the Hood

A pin set to `Pin.OUT` can be at one of two levels: on (3.3 volts) or off
(0 volts). That's called **digital output**, because there are only two
choices. When the pin is on, a small current flows through the LED and it
glows.

The board's makers wired a blue LED next to many pins so you can *see*
what each pin is doing. That's handy for finding bugs: if a light is on,
the pin is on.

## Check Your Understanding

1. What does `Pin.OUT` mean?
2. Why does `config.py` list only five blue LED pins when the board has 13
   blue LEDs?
3. What does the `finally` part do when you click Stop?

## Full Code

The kit's finished version of this lab is
[`blue-leds-up-down.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/blue-leds-up-down.py).

!!! mascot-celebration "Lights on!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You controlled five pins with a list and two loops, and you cleaned up
    after yourself like a pro. Next, let's get my wheels turning!
