# Lab 5: Measure Distance

The small black chip on the front of the robot is a **time-of-flight
distance sensor**. It shines an invisible laser and times how long the
light takes to bounce back. In this lab, we read it, turn its numbers
into centimeters, and calibrate it so 0 really means 0.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This sensor is my nose, and it's how I know something is in my way.
    Let's find out how far away your hand is!

## What You Need

- Your robot, plugged into your computer
- Your hand, or a book to hold in front of the sensor
- A ruler (optional)

## What You'll Learn

- How the board talks to the sensor over **I2C**
- How to read a distance in millimeters
- How to **calibrate** a sensor by finding its zero point

## Step 1: Find the Sensor

The sensor talks to the board over **I2C**, a two-wire connection that
many sensors share. Every device on I2C has its own **address**, like a
house number. Let's ask the bus who's there:

```python
from machine import Pin, I2C
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
print('Devices found:', i2c.scan())
```

You should see `Devices found: [41]`. Address 41 is the distance sensor.
If the list is empty, the sensor's cable is loose. Ask your teacher to
check it before you go on.

## Step 2: Read the Distance

Now let's read the sensor over and over and print each distance:

```python
from machine import Pin, I2C
from utime import sleep
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()          # keep measuring, so each read() is quick

while True:
    print(tof.read())    # the distance in millimeters
    sleep(0.1)
```

Move your hand toward the sensor and away again. The numbers get smaller
as your hand gets closer. Nothing in front of the sensor? You'll see a
big number like 8190. That's the sensor's way of saying "I see nothing".

!!! mascot-tip "Watch it as a graph"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    In Thonny, click **View → Plotter** while this program runs. Thonny
    draws your distances as a line that rises and falls as you move your
    hand. It's much easier to see than a wall of numbers!

## Step 3: Find the Zero Point

Touch the sensor with your finger and look at the number. It isn't 0!
Our robot's sensor reads about 70 mm even when your finger touches it.
This extra amount is called an **offset**, and every sensor's offset is a
little different.

The kit's program `tof-display-test.py` keeps track of the smallest
reading it has seen and shows it on the robot's screen:

![The OLED screen showing Thinking Spot, Distance 186 mm, and Smallest 71 mm](img/tof-display-test.png)
*The sensor test on the robot's screen. The smallest reading, 71 mm,
came from a finger touching the sensor.*

Run `tof-display-test.py` from the robot's files, and touch the sensor
with your finger. The **Smallest** number is your sensor's zero point.
Open `config.py` and put it in this line:

```python
TOF_ZERO_DISTANCE = 70
```

Now every program on the robot knows where "zero" is for *your* sensor.
That's called **calibration**.

## Step 4: Centimeters, Please

To get the real distance, we subtract the zero point. Dividing by 10
turns millimeters into centimeters:

```python
from machine import Pin, I2C
from utime import sleep
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN))
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()

while True:
    reading = tof.read()
    if reading > config.TOF_MAX_DISTANCE:
        print('Too far')
    else:
        print((reading - config.TOF_ZERO_DISTANCE) // 10, 'cm')
    sleep(0.2)
```

Hold your hand about 10 cm from the sensor, using a ruler if you have
one. Does the robot agree? The `if` hides readings beyond
`config.TOF_MAX_DISTANCE` (350 mm), so the robot only reports distances
it can trust, out to about 28 cm.

!!! mascot-thinking "Why calibrate?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    If my zero point were 30 mm too small, I'd think everything was 3 cm
    farther away than it really is. I'd turn too late and bump into
    things! A sensor is only as good as its calibration.

## Try It Yourself

- Point the sensor at something dark, then something shiny. Do the
  readings change?
- Print a warning, like `'Too close!'`, whenever something is closer than
  5 cm.
- Run Step 4 with the Plotter open and wave your hand slowly toward the
  sensor and back.

## What's Happening Under the Hood

The sensor's laser is **infrared**, a color of light our eyes can't see.
The sensor sends out a tiny flash and measures how long the light takes
to come back. Light is so fast that it crosses 10 cm in less than a
billionth of a second, so the sensor needs extremely precise timing
circuits inside.

The sensor's maker calls this measurement **time of flight**, because
it times the light's flight out and back. The `VL53L0X` module in the
robot's `lib` folder handles all the I2C messages for us. (If you used a
different VL53L0X driver in your MicroPython course, it may read the
distance with `tof.range` instead of `tof.read()`.)

## Check Your Understanding

1. What does the number 41 mean in `Devices found: [41]`?
2. Why doesn't the sensor read 0 when your finger touches it?
3. What does calibration mean?
4. Why do we subtract the zero point and then divide by 10?

## Full Code

The sensor test with the "Smallest" display is
[`tof-display-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/tof-display-test.py).

!!! mascot-celebration "I can see!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You read a laser sensor over I2C and calibrated it, just like
    engineers do with real robots. Next, let's put those numbers on my
    screen!
