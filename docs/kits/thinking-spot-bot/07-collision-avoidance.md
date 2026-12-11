# Lab 7: Avoid Collisions

You've tested every part of the robot on its own. Now we put them
together: the distance sensor watches the road, the motors drive, the
NeoPixels show what the robot decided, and the speaker beeps when it
turns. The result is a robot that steers around things by itself.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This is the big one! You're about to write a real collision-avoidance
    program, the same idea that helps self-driving cars and robot vacuums
    stay out of trouble. Let's make it roll!

## What You Need

- Your robot, with batteries in and its power switch on
- A book to prop the robot on, and some open floor space
- A few obstacles, like books or shoes

## What You'll Learn

- How a robot follows a **sense, decide, act** loop
- How to combine code from earlier labs into one program
- How `random` keeps the robot from getting stuck

## The Robot's Plan

Before writing code, engineers plan what the robot should do. Ours
repeats these steps, over and over, many times a second:

1. **Sense:** read the distance to the nearest thing ahead.
2. **Decide:** is it closer than 12 cm?
3. **Act, if the path is clear:** drive forward, glowing green.
4. **Act, if something is close:** back up (purple), then spin left or
   right at random (red or blue, with a beep).
5. Go back to step 1.

Turning in a random direction is a simple trick that works surprisingly
well. If the robot always turned the same way, it could get stuck going
back and forth in a corner.

## Step 1: Set Up Every Part

The program comes in three parts. Type all three, one after another, into
a single new file in Thonny. Part 1 sets up the motors, lights, speaker,
and sensor, the same way you did in Labs 2 to 5:

```python
from machine import Pin, PWM, I2C
from neopixel import NeoPixel
from utime import sleep
import random
import VL53L0X
import config

POWER = 30000          # motor power, out of 65535
TURN_DISTANCE = 12     # turn when something is closer than this (cm)

right_forward = PWM(Pin(config.RIGHT_FORWARD_PIN))
right_reverse = PWM(Pin(config.RIGHT_REVERSE_PIN))
left_forward = PWM(Pin(config.LEFT_FORWARD_PIN))
left_reverse = PWM(Pin(config.LEFT_REVERSE_PIN))
for motor in (right_forward, right_reverse, left_forward, left_reverse):
    motor.freq(config.MOTOR_PWM_FREQUENCY)

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)
speaker = PWM(Pin(config.SPEAKER_PIN))
i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()
```

`POWER` and `TURN_DISTANCE` are written in capital letters because they
are **settings**: numbers we choose once and might want to change later.
Putting them at the top makes them easy to find.

## Step 2: Add Helper Functions

Part 2 adds three small functions. `drive()` sets all four motor pins
and the NeoPixel color in one call, so the rest of the program stays
short:

```python
def drive(right_fwd, right_rev, left_fwd, left_rev, color):
    right_forward.duty_u16(right_fwd)
    right_reverse.duty_u16(right_rev)
    left_forward.duty_u16(left_fwd)
    left_reverse.duty_u16(left_rev)
    strip.fill(color)
    strip.write()

def beep(frequency):
    speaker.freq(frequency)
    speaker.duty_u16(1000)
    sleep(0.1)
    speaker.duty_u16(0)

def get_distance():
    # the distance in centimeters, measured from the sensor's zero point
    return (tof.read() - config.TOF_ZERO_DISTANCE) // 10
```

When nothing is in range, `get_distance()` returns a very big number.
That's exactly what we want: a big distance means the path is clear.

!!! mascot-tip "Name your moves"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    `drive(POWER, 0, POWER, 0, green)` is shorter than six separate lines,
    and much easier to read. When you find yourself copying the same lines
    again and again, that's a sign they want to be a function.

## Step 3: The Main Loop

Part 3 is the plan from the top of this page, turned into code. The
`finally` part stops the motors and turns the lights yellow when you
click **Stop**:

```python
try:
    while True:
        if get_distance() < TURN_DISTANCE:
            drive(0, POWER, 0, POWER, (40, 0, 50))      # back up: purple
            sleep(0.4)
            if random.random() < 0.5:
                drive(POWER, 0, 0, POWER, (50, 0, 0))   # spin: red
                beep(500)
            else:
                drive(0, POWER, POWER, 0, (0, 0, 50))   # spin the other way: blue
                beep(700)
            sleep(0.4)
        else:
            drive(POWER, 0, POWER, 0, (0, 50, 0))       # forward: green
finally:
    drive(0, 0, 0, 0, (50, 30, 0))                      # stop, yellow
    speaker.duty_u16(0)
```

`random.random()` picks a number between 0 and 1. Half the time it's
below 0.5, so the robot turns each way about half the time.

## Step 4: Test It

1. **Wheels up first.** Prop the robot on a book and click **Run**. The
   wheels spin forward and the lights turn green. Move your hand toward
   the sensor. The wheels should reverse (purple), then spin opposite
   ways with a beep (red or blue).
2. **Then on the floor.** Click **Stop**, set the robot on the floor, and
   run it again. Walk behind it, holding the USB cable loosely so it
   doesn't pull. Put a book in its path and watch it turn away.

!!! mascot-encourage "It bumped into something? Good!"
    ![Sparky encouraging](../../img/mascot/encouraging.png){ class="mascot-admonition-img" }
    Every robot crashes while its makers tune it. If I hit things, try a
    bigger `TURN_DISTANCE`. If I turn too little, make the second
    `sleep(0.4)` longer. If I'm too fast to react, lower `POWER`. Change
    one number at a time, and test again. That's how engineers tune.

## Try It Yourself

- Find the best `TURN_DISTANCE` for your robot. Is it the same on a
  smooth floor and on carpet?
- Add a "backing up" sound, like the one you invented in Lab 4.
- Light up the blue LEDs from Lab 1 to show how much room is ahead: more
  lights for more room.

## What's Happening Under the Hood

Each pass through the loop takes about as long as one sensor
measurement, around 33 thousandths of a second. That means the robot
checks the road about 30 times every second while it drives forward.

This program has a weak spot. If the sensor's cable comes loose,
`tof.read()` fails with an error and the program stops. The kit's
finished version, `collision-avoidance-tof.py`, catches that error,
stops the motors, glows red, and buzzes until the sensor answers again.
It also lights up the blue LEDs as a distance bar.

## Check Your Understanding

1. What are the three steps of the robot's loop?
2. Why does the robot turn in a random direction instead of always the
   same way?
3. What does the `finally` part do, and why does it matter for a robot?
4. The robot keeps hitting walls. Name two settings you could change.

## Full Code

The kit's finished collision-avoidance program is
[`collision-avoidance-tof.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/collision-avoidance-tof.py).

!!! mascot-celebration "You built a self-driving robot!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Sense, decide, act, repeat: you just wrote the loop at the heart of
    almost every robot in the world. You built this. YOU made me drive
    around on my own. That's engineering!
