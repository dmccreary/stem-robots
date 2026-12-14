# Lab 1: Blink the Onboard LED

!!! mascot-welcome "Welcome, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Before we wire up a single part, let's make sure the Pico can run our
    code. One blinking light tells us the whole chain works: computer,
    cable, Pico, and program.

Every Raspberry Pi Pico has a small green LED built right onto the
board. In this lab, you'll make it blink once a second. No wiring is
needed yet.

## What You Need

- Your Raspberry Pi Pico, plugged into your computer with a USB cable
- Thonny, open and connected to the Pico

## What You'll Learn

- What a **GPIO pin** is and how to turn one on and off
- Why every program in this kit reads its pin numbers from `config.py`
- How a `while True:` loop keeps a program running

## Step-by-Step

### Step 1: Find the LED in config.py

Open `config.py` and find this line:

```python
BUILT_IN_LED_PIN = "LED"
```

A **GPIO pin** (General Purpose Input/Output) is a pin that a program
can turn on, turn off, or read. Most GPIO pins have numbers, like GP0 or
GP12. The onboard LED has a special name, `"LED"`, that works on every
kind of Pico.

### Step 2: Run the Program

Open `01-blink-on-board-led.py` and press **Run** (F5). The green LED on
the Pico should blink on and off. The console prints `LED on` and
`LED off` each time it changes.

### Step 3: Read the Code

```python
led = Pin(config.BUILT_IN_LED_PIN, Pin.OUT)  # an output pin

while True:
    led.on()
    sleep(0.5)    # wait half a second
    led.off()
    sleep(0.5)
```

`Pin.OUT` tells the Pico that we will send a signal *out* on this pin.
The loop turns the LED on, waits half a second, turns it off, and waits
again. One full blink takes one second.

!!! mascot-tip "One file holds every pin number"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Every lab in this kit imports `config.py` instead of typing pin
    numbers. If you ever move a wire, change one number in `config.py`
    and every program follows along.

### Step 4: Stop the Program

Click the red **Stop** button in Thonny, or press **Ctrl+C**. The
program prints `Stopped`, and the `finally:` block turns the LED off so
it doesn't stay stuck on.

## Try It Yourself

- Change both `sleep(0.5)` lines to `sleep(0.1)`. How does the blink
  change?
- Make the LED stay on for 1 second and off for only 0.2 seconds. What
  does that pattern remind you of?

## Check Your Understanding

1. What does GPIO stand for?
2. What does `Pin.OUT` tell the Pico?
3. Why does one full blink take one second when each `sleep()` is only
   half a second?
4. What job does the `finally:` block do when you stop the program?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/01-blink-on-board-led.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/01-blink-on-board-led.py).

!!! mascot-celebration "Your code is running on a real chip!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    That blink is your program controlling real electricity. Now we know
    the Pico is ready. Next, let's go find the distance sensor!
