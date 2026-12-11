# Lab 8: Wave to Start

In this lab, we explore `main.py`, the program the robot runs every time
it powers on. It waits politely on a standby screen, starts driving when
you wave at it, and uses its screen, lights, and speaker to tell you
everything it's doing.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This is my favorite program, because it's the one I run when I'm on my
    own, with no computer attached. Wave hello, and off I go!

## What You Need

- Your robot, with batteries in
- Thonny, to read and change `main.py`
- Some open floor space

## What You'll Learn

- How a robot can be in different **states**, like "waiting" and
  "driving"
- How one variable can remember which state the robot is in
- How a robot can report its status with a screen, colors, and sounds

## Step 1: Meet main.py

When a MicroPython board powers on, it looks for a file called `main.py`
and runs it. That's how the robot can work with no computer attached.

Put the robot on the floor and switch it on. First you'll hear a rising
chime, then the screen shows the logo with the word **Standby** and the
distance to whatever is in front of the sensor. The NeoPixels slowly fade
through the rainbow while it waits.

Hold your hand closer than 10 cm in front of the sensor. The robot chirps,
turns green, and drives off, avoiding obstacles just like your Lab 7
program. Here are the screens it shows along the way:

![An animation of the robot's screens: Starting, Standby with Too far, Standby with 23 cm, Driving with 9 cm, Sensor error, and Stopped](img/main-screens.gif)
*Every screen `main.py` draws, made by running the real program in a
simulator.*

## Step 2: Two States

The robot is always in one of two **states**: waiting for a wave, or
driving. It remembers which one with a single variable that is either
`True` or `False`. This program shows the idea without the motors, so
it's safe to run on your desk:

```python
from machine import Pin, I2C
import VL53L0X
import config
import logo

START_DISTANCE = 10      # wave closer than this (cm) to start

oled = config.init_display()
i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()

driving = False          # the robot starts out waiting
while not driving:
    cm = (tof.read() - config.TOF_ZERO_DISTANCE) // 10
    oled.fill(0)
    logo.draw(oled)
    oled.text('Standby', 0, 44)
    oled.text(str(cm) + ' cm', 0, 54)
    oled.show()
    if cm < START_DISTANCE:
        driving = True   # a hand! switch to the driving state
print('Go!')
```

The loop keeps running while `driving` is `False`. A wave sets it to
`True`, so the loop ends and the program prints `Go!`.

!!! mascot-thinking "A robot with a memory"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    My sensor only sees your hand for a moment. Once you pull it away, how
    do I remember that I'm supposed to keep driving? The `driving`
    variable! A variable that remembers what mode a program is in is
    called its **state**.

## Step 3: Read the Real main.py

In Thonny, open `main.py` from the robot's files. Scroll down to the
`main()` function. Here it is:

```python
def main():
    driving = False
    while True:
        distance = get_distance()
        if distance == SENSOR_ERROR:
            print('the distance sensor did not answer')
            show_sensor_error()
            sleep(0.5)
            continue
        if not driving:
            # wave your hand in front of the sensor to start driving
            if distance < START_DISTANCE:
                print('hand seen at', distance, 'cm - starting to drive')
                play_go()
                driving = True
            else:
                update_display("Standby", distance)
                rainbow_step()
        # not "else": a hand wave starts driving in this same pass
        if driving:
            update_display("Driving", distance)
            if distance < TURN_DISTANCE:
                back_up_and_turn()
            else:
                forward()
```

You've seen every piece of this before. `get_distance()` is your Lab 5
code. `play_go()` is the chirp from Lab 4. `rainbow_step()` fades the
NeoPixels from Lab 3, and `back_up_and_turn()` is the turn from Lab 7.
The `driving` variable picks which half of the loop runs.

The robot tells you what it's doing in three ways at once:

| What the robot is doing | Screen | NeoPixels | Speaker |
|---|---|---|---|
| Powering up | Starting | off | rising chime |
| Waiting for a wave | Standby + distance | slow rainbow | quiet |
| Saw a hand, starting | Driving + distance | green | quick chirp |
| Driving forward | Driving + distance | green | quiet |
| Backing up | Driving + distance | purple | quiet |
| Turning | Driving + distance | red or blue | short beep |
| Sensor not answering | Sensor error | red | low buzz, repeating |
| Stopped | Stopped | yellow | quiet |

!!! mascot-tip "Save a copy first"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    Before you change `main.py`, use **File → Save as** to save a copy
    on your computer. If your changes go wrong, you can put the original
    back on the robot in seconds.

## Try It Yourself

Open `main.py` from the robot, make a change, and save it back to the
robot. Then unplug the USB cable, switch the robot off and on again, and
test it on the floor.

- Change `START_DISTANCE` so the robot only starts when your hand is
  very close, like 5 cm.
- Give "backing up" its own sound. (Hint: look at the `reverse()`
  function, and the `play_note()` function it can call.)
- Change the standby screen to say your name instead of "Standby".

## What's Happening Under the Hood

Professional engineers often draw a robot's states as circles with
arrows between them, called a **state diagram**. Ours has two circles,
"Standby" and "Driving", and one arrow between them labeled "hand closer
than 10 cm". Self-driving cars, elevators, and traffic lights are all
designed with state diagrams. Theirs just have more circles.

The screen only redraws when something on it changes. `update_display()`
remembers the last thing it drew and skips the redraw if nothing is
different. That saves time, so the robot can check its sensor more often.

## Check Your Understanding

1. What file does the robot run when it powers on?
2. What are the robot's two states, and what makes it switch between them?
3. Why does the robot need a variable to remember that it's driving?
4. What do a red light and a low buzz mean?

## Full Code

The complete program is
[`main.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/main.py).

!!! mascot-celebration "You finished the whole kit!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Lights, motors, colors, sounds, a laser sensor, a screen, and a robot
    that waits for your wave and drives on its own. You tested every part,
    put them all together, and now you understand every line of my main
    program. Double thumbs-up, engineer!
