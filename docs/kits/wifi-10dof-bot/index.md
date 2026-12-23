# WiFi 10-DOF Bot

!!! mascot-welcome "Welcome, Makers!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This robot can feel how it tips and turns, then tell you about it over Wi-Fi.
    Let's build it!

<figure markdown="span">
  ![Side view of the WiFi 10-DOF Bot with its display, sensor, and Robo Pico board](./robot-side-view.jpg){ width="600" }
  <figcaption>The finished robot. The display is at the front and the sensor sits on a small red breadboard.</figcaption>
</figure>

## Summary

In this kit you connect a small screen, a 10-DOF sensor, and a distance sensor to a Raspberry Pi
Pico W. The Pico W is a tiny computer with built-in Wi-Fi. It plugs into the
Cytron Robo Pico board, which drives the motors. You will read the sensor, show
the results, turn the robot an exact amount, and view the readings on a web page.

## Concepts Covered

1. I2C, a way to talk to several chips over two wires
2. SPI, a faster way to send data to the display
3. Gyroscope, accelerometer, magnetometer, and air pressure sensor
4. Gyroscope bias
5. Feedback control
6. Web servers
7. Time-of-flight distance measuring
8. Compass calibration

## Prerequisites

You should know how to run a MicroPython program and how the
[base robot](../base-bot/index.md) motors work.

## Parts List

| Part | Purpose |
|------|---------|
| Raspberry Pi Pico W | The computer, with Wi-Fi |
| Cytron Robo Pico board | Motor driver, button, and connectors |
| 128x64 SPI OLED display (SSD1306) | The screen |
| 10-DOF sensor module | Senses motion, direction, and pressure |
| VL53L0X time-of-flight sensor | Measures distance to objects |
| Robot chassis with two motors and a battery pack | The body |

"10-DOF" means ten degrees of freedom, or ten measurements. The gyroscope,
accelerometer, and magnetometer each measure three directions. Air pressure is
the tenth.

## Meet the Sensor

<figure markdown="span">
  ![Front of the 10-DOF sensor board showing its chips, pin names, and X, Y, and Z arrows](./sensor-front.jpg){ width="600" }
  <figcaption>The front. The arrows show the X, Y, and Z directions the sensor measures.</figcaption>
</figure>

<figure markdown="span">
  ![Back of the 10-DOF sensor board listing its voltage range and chip names](./sensor-back.jpg){ width="600" }
  <figcaption>The back lists the chips: LSM303DLHC, L3GD20, and BMP180.</figcaption>
</figure>

| Chip | What it measures |
|------|------------------|
| L3GD20 | Turning speed (gyroscope) |
| LSM303DLHC | Acceleration and magnetic direction |
| BMP180 | Temperature and air pressure |

## Wiring

| Display pin | Robo Pico pin |
|-------------|---------------|
| SCL | GP2 |
| SDA | GP3 |
| RES | GP4 |
| DC | GP5 |
| CS | GP6 |
| GND | GND |

Connect the display power wire the same way as on your other kits. Plug the
sensor into the **Grove 4** port, so SDA goes to GP16 and SCL goes to GP17.
Grove is a style of four-wire plug.

Plug the distance sensor into the **Grove 6** port. Its data wire (SDA) goes to
GP26 and its clock wire (SCL) goes to GP27.

Power the sensor through its **VIN** pin, and connect **GND** to ground. The
pin next to VIN, marked **3Vo**, is a power *output*. Do not connect power to it.

All the programs are in
[`src/kits/wifi-10dof-bot`](https://github.com/dmccreary/stem-robots/tree/main/src/kits/wifi-10dof-bot).
Run `./upload-code.sh` in that folder to copy them to your Pico W.

## Step 1: Find the Sensor

Run `01-probe.py`. It asks each chip for its ID and should end with `TEST PASS`.

```python
import config

i2c = config.init_i2c()   # set up the two sensor wires
print([hex(address) for address in i2c.scan()])
```

This code lists the address of every chip that answers. You should see four.

## Step 2: Test the Display

Run `02-display-test.py`.

```python
import config

oled = config.init_display()
oled.text("Hello, robot!", 0, 0)
oled.show()               # send the drawing to the screen
```

Nothing appears until you call `show()`.

## Step 3: Read the Sensor

Run `03-sensor-stream.py`, then tip and spin the robot.

```python
from robot import Sensors

sensors = Sensors()
reading = sensors.read()
print(reading["pitch"], reading["roll"])   # tip angles in degrees
```

**Pitch** is how far the nose tips up or down. **Roll** is how far the robot
leans to one side.

!!! mascot-thinking "Why is the turn rate not zero?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Hold the robot still and watch the turn rate. That leftover number is the
    gyroscope's **bias**, or built-in error. How could we remove it?

## Step 4: Show Readings on the Screen

Run `04-display-sensors.py`. Then try `main.py`, which draws a bubble level and
a compass needle. The needle shows which way the robot faces, with north at the top of the screen.
The compass is only a rough guide until you finish Step 9.

## Step 5: Test the Motors

Lift the wheels off the table.

**First, test without any code.** The Robo Pico has a small test button for each
motor output, next to the motor connections. Hold one down and a wheel should
spin. This checks your motor wires and battery.

| Button | Pin | The code uses it for |
|--------|-----|----------------------|
| M2B | GP11 | Left wheel forward |
| M2A | GP10 | Left wheel backward |
| M1A | GP8 | Right wheel forward |
| M1B | GP9 | Right wheel backward |

Forward means toward the screen.

If a button spins the wrong wheel or the wrong way, swap the motor wires to match
the table.

**Then, test your code.** Run `05-motor-test.py` and press the **GP20**
button. The robot should go forward, turn right, then turn left.

!!! mascot-warning "Switch On the Battery"
    ![Sparky warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    A USB cable alone will not run the motors, makers. Check your battery
    switch before you change any code.

## Step 6: Turn Exactly 90 Degrees

Run `06-turn-90-degrees.py` on the floor. The robot keeps adding up how far it
has turned, then stops at 90.

```python
rate = sensors.gyro.read_dps()[2] - bias      # degrees per second
angle += rate * seconds_since_last_reading    # add this small turn
```

This is **feedback control**: the robot measures what it is doing and uses that
to decide when to stop.

## Step 7: Make a Web Dashboard

Copy `secrets_template.py` to `secrets.py` and add your Wi-Fi name and password.
Upload again and run `07-web-dashboard.py`. Type the address on the screen into
a browser on the same network.

## Step 8: Measure Distance

Run `08-distance.py` and move your hand in front of the sensor.

```python
import config

sensor = config.init_distance()
print(sensor.read())      # distance in millimeters
```

A **time-of-flight** sensor times how long light takes to bounce back. The
light is invisible, and a longer trip means a farther object.

Sensors are rarely perfect. Ours reads 6 cm with a finger touching it, so the
program subtracts `TOF_ZERO_MM` from `config.py`. The `print` line above shows
the reading before that correction.

## Step 9: Calibrate the Compass

Magnets in the motors pull on the compass. Run `09-calibrate-compass.py`. When
the screen says to turn, spin the robot slowly in a full circle on a flat table.
Keep it away from laptops and metal.

```python
x_offset = (max(xs) + min(xs)) / 2   # center of the circle of readings
x = x - x_offset                     # remove the motors' pull
```

The program saves its results in `calibration.json`, and the other programs
use them. Calibrate again if you move the sensor or the motors.

## Key Takeaways

- One pair of wires can carry data for several chips.
- Real sensors have errors that your code must measure.
- Feedback lets a robot correct itself instead of guessing.

!!! mascot-celebration "You Did It!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Your robot can now sense its world and share what it feels. Great
    engineering, makers!
