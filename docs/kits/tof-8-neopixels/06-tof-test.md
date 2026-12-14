# Lab 6: Read the Distance

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Now for the sensor! In this lab, we print every distance reading so
    we can see what the sensor really reports. Some of the numbers might
    surprise you.

This program prints the sensor's **raw** readings, the numbers exactly
as the sensor sends them. When you stop it, the program also prints the
lowest real reading it saw.

## What You Need

- The VL53L0X sensor, already found by the probe in Lab 2

## What You'll Learn

- How to start the sensor and read distances in millimeters
- What the sensor reports when it sees nothing
- How to keep track of the smallest number in a stream of readings

## Step-by-Step

### Step 1: Run the Program and Move Your Hand

Open `06-tof-test.py` and press **Run**. Slowly lower your hand toward
the sensor, then raise it again. Numbers stream down the console, one
for each reading. They are in millimeters, and 10 millimeters is 1
centimeter.

!!! mascot-tip "Turn the numbers into a graph"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    In Thonny, open **View > Plotter** while the program runs. Each
    number becomes a point on a live graph. Move your hand up and down
    and watch the line follow it!

### Step 2: Read the Sensor

```python
tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
tof.start()   # measure all the time, so each read() is quick

while True:
    distance = tof.read()   # millimeters
    print(distance)
```

`tof.start()` tells the sensor to keep measuring on its own.
`tof.read()` grabs the newest measurement.

### Step 3: Notice the Strange Numbers

Look closely at your readings. You'll see three surprises:

| Reading | What it means |
|---|---|
| About 8190 | Nothing is in front of the sensor |
| A lone 0 among the 8190s | A glitch, not a real distance |
| About 26 to 30 with a finger touching | The sensor's leftover, its **zero point** |

When we built this kit, the sensor sometimes reported 0 with nothing in
front of it. A finger touching the sensor never read less than about 26.
So 0 can't be a real distance.

### Step 4: Find the Lowest Real Reading

Touch the sensor with a finger, then press **Ctrl+C**. The program
prints something like:

```text
Lowest reading: 27 mm
This is useful for zero calibration
```

Here is how it keeps track:

```python
# Skip the 0 glitches and the "nothing there" readings
if 0 < distance < config.TOF_NO_TARGET:
    if lowest is None or distance < lowest:
        lowest = distance
```

The program only counts readings between 0 and 8000. Each time it sees
a smaller one, it remembers that instead.

## Try It Yourself

- Hold a white sheet of paper over the sensor, then a black one. Do they
  give the same distance?
- How far away can you move your hand before the sensor reports about
  8190?

## Check Your Understanding

1. What unit does the sensor use for distance?
2. What does a reading of about 8190 mean?
3. Why does the program skip readings of 0?
4. Why isn't the reading 0 when your finger touches the sensor?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/06-tof-test.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/06-tof-test.py).

!!! mascot-celebration "You're reading real distances!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You measured distance with a beam of light, and you spotted the
    sensor's glitches like a real engineer. That lowest number is the
    key to our next lab: calibration!
