# Lab 2: Test the Motors

Each wheel has its own motor. In this lab, we spin each wheel forward and
backward, one at a time, to make sure every motor is wired the right way
round. Then we make the whole robot spin in place.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Wheels are how I get around! Before I drive anywhere, let's check that
    "forward" really means forward for both of my wheels.

## What You Need

- Your robot, plugged into your computer
- Batteries in the robot, with its power switch on
- A book or box to set the robot on, so its wheels spin in the air

## What You'll Learn

- How **PWM** sets a motor's power
- Why each motor has a *forward* pin and a *reverse* pin
- How a two-wheeled robot turns

## Step 1: Spin One Wheel

Each motor has two pins. Power on the **forward** pin spins the wheel one
way, and power on the **reverse** pin spins it the other way. We control
the power with **PWM**, short for pulse-width modulation. The pin flicks
on and off about 2,000 times a second, and `duty_u16()` sets how much of
each flick is "on", from 0 (stopped) to 65535 (full power).

Set the robot on its book, then run this:

```python
from machine import Pin, PWM
from utime import sleep
import config

right_forward = PWM(Pin(config.RIGHT_FORWARD_PIN))
right_forward.freq(config.MOTOR_PWM_FREQUENCY)

right_forward.duty_u16(30000)   # a bit less than half power
sleep(2)
right_forward.duty_u16(0)       # stop
```

The right wheel should spin forward for two seconds, then stop.

!!! mascot-warning "Wheels up!"
    ![Sparky warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    If my wheels are touching the table, I'll drive right off the edge!
    Always prop me up on a book before you run a motor test.

## Step 2: Test All Four Directions

Now let's check every wheel in both directions. A list of pairs keeps
each test's name next to its pin:

```python
from machine import Pin, PWM
from utime import sleep
import config

tests = [
    ('right wheel forward', config.RIGHT_FORWARD_PIN),
    ('right wheel reverse', config.RIGHT_REVERSE_PIN),
    ('left wheel forward', config.LEFT_FORWARD_PIN),
    ('left wheel reverse', config.LEFT_REVERSE_PIN),
]

for name, pin_number in tests:
    print(name)
    motor = PWM(Pin(pin_number))
    motor.freq(config.MOTOR_PWM_FREQUENCY)
    motor.duty_u16(30000)
    sleep(2)
    motor.duty_u16(0)
    sleep(1)
```

Thonny prints the name of each test as it starts. Watch the wheels and
check that each one does what the name says.

If a wheel spins backward when the program says "forward", it's not
broken. Its two wires are just swapped. Open `config.py` on the robot
and swap that motor's two numbers. For example, if the right wheel is
backward, change:

```python
RIGHT_FORWARD_PIN = 8
RIGHT_REVERSE_PIN = 9
```

to:

```python
RIGHT_FORWARD_PIN = 9
RIGHT_REVERSE_PIN = 8
```

Save `config.py` and run the test again.

## Step 3: Spin in Place

A two-wheeled robot turns by running its wheels in *opposite*
directions. This program spins the right wheel forward and the left
wheel backward. It has a `finally`, so the motors always stop:

```python
from machine import Pin, PWM
from utime import sleep
import config

right_forward = PWM(Pin(config.RIGHT_FORWARD_PIN))
left_reverse = PWM(Pin(config.LEFT_REVERSE_PIN))
for motor in (right_forward, left_reverse):
    motor.freq(config.MOTOR_PWM_FREQUENCY)

try:
    right_forward.duty_u16(30000)
    left_reverse.duty_u16(30000)
    sleep(1)
finally:
    right_forward.duty_u16(0)    # stop, even if you click Stop early
    left_reverse.duty_u16(0)
```

Now take the robot off the book and put it on the floor. Run the program
again and watch which way it spins.

!!! mascot-thinking "Which way did I turn?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    The robot's full program calls this move `turn_right()`. Did I really
    spin to the right? Picture each wheel pushing the ground, and you'll
    see why the answer surprises a lot of engineers. If the name is wrong,
    you've found a real bug, and you can fix it!

## Try It Yourself

- Change the power from 30000 to 15000. Does the wheel still turn? Many
  motors need a minimum amount of power before they start moving at all.
- Make the robot spin the other way.
- Make the robot drive straight forward for one second. Which two pins
  do you need?

## What's Happening Under the Hood

The Maker Pi board has a motor driver chip with an **H-bridge** for each
motor. An H-bridge works like a set of switches that can send current
through the motor in either direction. Current one way spins the wheel forward. Current the
other way spins it backward. That's why each motor needs two pins.

PWM controls *how much* power gets through. The motor can't start and
stop 2,000 times a second, so it just feels the average. Half
of each flick "on" feels like about half power.

## Check Your Understanding

1. What does `duty_u16(0)` do to a motor?
2. A wheel spins backward when the test says "forward". What do you
   change, and where?
3. How does a robot with two wheels turn?

## Full Code

The kit's motor test is
[`motor-connection-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/motor-connection-test.py).
It also beeps and changes the NeoPixel colors for each test. If a program
ever crashes and leaves the motors running, run
[`stop-all-motors.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/stop-all-motors.py).

!!! mascot-celebration "My wheels work!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You tested all four motor directions and learned how a two-wheeled
    robot turns. That's real engineering! Next, let's add some color.
