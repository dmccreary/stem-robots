# Lab 3: Press the Buttons

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Our kit has two buttons for changing the light show. Before we trust
    them, let's test them. We'll learn how a pin can "read" a button,
    and why a hidden resistor inside the Pico makes it work.

In this lab, the console tells you every time you press or release a
button. The Pico's own LED also lights up while a button is held down.

## What You Need

- The two buttons wired to GP14 and GP15 (see the
  [wiring table](index.md#mode-buttons))

## What You'll Learn

- How a **digital input pin** reads a button
- What a **pull-up resistor** does
- How to notice the moment a button goes *down*

## Step-by-Step

### Step 1: Run the Test

Open `03-buttons-test.py` and press **Run**. First, the program prints
each button's level before you touch it. Both should read 1:

```text
  NEXT button on GP14: 1
  PREVIOUS button on GP15: 1
```

Now press each button a few times. The console prints which button you
pressed and counts the presses.

### Step 2: Understand the Pull-Up Resistor

Each button connects its pin to GND when you press it. But what does the
pin read when the button is *not* pressed? Without help, the pin would
float and read random values.

A **pull-up resistor** fixes that. It gently pulls the pin up to 1
whenever nothing else is connected. The Pico has one built in for every
GPIO pin, and `Pin.PULL_UP` turns it on:

```python
next_button = Pin(config.NEXT_BUTTON_PIN, Pin.IN, Pin.PULL_UP)
```

So the pin reads **1 when the button is up** and **0 while it's
pressed**. That might feel backwards, but it's how most buttons are
wired.

!!! mascot-warning "Pressed reads 0, not 1"
    ![Sparky with a warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    This one trips up almost everyone the first time. With a pull-up
    resistor, `button.value() == 0` means *pressed*. If your program
    acts like a button is always held down, check for a flipped test.

### Step 3: Catch the Moment of a Press

The program remembers each button's last value. A press is the moment
the value changes from 1 to 0:

```python
value = button.value()
if value != last_values[i]:   # did it change?
    if value == 0:            # it went down: a press
        press_counts[i] += 1
```

Watching for a *change* means one press counts once, even if you hold
the button down for a long time.

### Step 4: Check Which Button Is Which

Press the button you think of as NEXT. Does the console say `NEXT`? If
your buttons are the other way around, swap the two numbers in
`config.py`:

```python
NEXT_BUTTON_PIN = 14
PREVIOUS_BUTTON_PIN = 15
```

## Try It Yourself

- Press both buttons at the same time. Does the Pico's LED stay on
  until you let go of both?
- Change `sleep(0.02)` to `sleep(1)`. Now try a quick tap. Why does the
  program miss some presses?

## Check Your Understanding

1. What does a pull-up resistor do for a pin with nothing connected?
2. When `Pin.PULL_UP` is on, what value does the pin read while you
   press the button?
3. Why does the program look for a *change* instead of just checking
   whether the button is down?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/03-buttons-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/03-buttons-test.py).

!!! mascot-celebration "Both buttons work!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You can now read a real switch with code. Those two buttons will
    change our light shows in Lab 9. Next, let's light up the strip!
