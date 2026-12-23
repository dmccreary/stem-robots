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

## Step 1: Blink the Light

Run `01-blink-onboard-led.py`. A tiny light on the Pico W should blink.

```python
led = Pin("LED", Pin.OUT)
led.on()
```

This code turns the light on. If it blinks, your computer can talk to the robot.

## Step 2: Find the Sensors

Run `02-probe.py`. It checks the whole robot without moving it, and should end
with `TEST PASS`. It also reports memory, storage, and files. If you need help,
copy everything it prints and send it to your mentor.

```python
i2c = config.init_i2c()   # set up the two sensor wires
print([hex(address) for address in i2c.scan()])
```

This code lists the address of every chip that answers on those wires.

## Step 3: Say Hello

Run `03-display-test.py`.

```python
oled = config.init_display()
oled.text("Hello World!", 16, 28)
oled.show()               # send the drawing to the screen
```

Nothing appears until you call `show()`.

## Step 4: Button and Sound

The Robo Pico's buttons look alike and have tiny labels. **GP20** is the one your
programs read. The button marked **RS** is reset, which stops your program and
restarts the robot. A small sticker or paint dot on GP20 helps you find it.

Run `04-button-and-sound.py` and press the **GP20** button. The robot beeps and
counts each press.

```python
if button.value() == 0:   # 0 means pressed
    count += 1
```

## Step 5: Colored Lights

Run `05-neopixel-colors.py`. A **NeoPixel** is a light that can show any color.

```python
pixels[0] = (40, 0, 0)    # red, green, blue
pixels.write()
```

## Step 6: Measure Distance

Run `06-distance.py` and move your hand in front of the sensor.

```python
sensor = config.init_distance()
print(sensor.read())      # distance in millimeters
```

A **time-of-flight** sensor times how long light takes to bounce back. A longer
trip means a farther object. Our sensor reads 6 cm with a finger touching it,
so the program subtracts `TOF_ZERO_MM` from `config.py`.

## Step 7: Read the Motion Sensor

Run `07-sensor-stream.py`, then tip and spin the robot.

```python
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

### Graph the Motion

In Thonny, choose **View > Plotter** and run `07b-accelerometer-plot.py`. Three
lines show the X, Y, and Z directions. Tip the robot and watch them change. A
value near 1000 means 1 g, the pull of gravity.

Then run `07c-turn-plot.py`. It uses the compass to graph how many degrees the
robot has turned. Turn it right and the line goes up. Turn it left and the line
goes down. Press **GP20** to start again at zero.

## Step 8: Show Readings on the Screen

Run `08-display-sensors.py`. Then try `main.py`, which draws a bubble level and
a compass needle. The needle shows which way the robot faces, with north at the
top of the screen.

## Step 9: Test the Motors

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

**Then, test your code.** Run `09-motor-test.py` and press **GP20**. The robot
should go forward, turn right, then turn left.

!!! mascot-warning "Switch On the Battery"
    ![Sparky warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    A USB cable alone may not run the motors, makers. Check your battery
    switch before you change any code.

## Step 10: Calibrate the Compass

Magnets in the motors pull on the compass. Run `10-calibrate-compass.py` and
press **GP20**. Turn the robot slowly on one spot, two full circles. The screen
counts how much of the circle it has seen, up to 12 out of 12. Keep the robot
flat and away from laptops, monitors, and metal. These can bend the compass
reading even after calibration.

```python
x_offset = (max(xs) + min(xs)) / 2   # center of the circle of readings
x = x - x_offset                     # remove the motors' pull
```

The program saves its results in `calibration.json`. Calibrate again if you move
the sensor or the motors.

## Step 11: Turn 90 Degrees

Finish Step 10 first. Then run `11-turn-90-degrees.py` on the floor and press
**GP20**.

```python
turned += angle_change(last, heading)   # add up how far we have turned
```

The robot turns a little, stops, and checks the compass. It repeats until it has
turned about 90 degrees. This is **feedback control**: the robot measures what
it is doing and uses that to decide when to stop.

## Step 12: Avoid Obstacles

Run `12-collision-avoidance.py` on the floor. Press **GP20** to start, and press
it again to stop.

```python
if distance < TOO_CLOSE_MM:
    motors.turn_right()
else:
    motors.forward()
```

The robot drives until something is close, then turns away.

## Step 13: Make a Web Dashboard

Copy `secrets_template.py` to `secrets.py` and add your Wi-Fi name and password.
Upload again and run `13-web-dashboard.py`. Type the address on the screen into
a browser on the same network.

## Key Takeaways

- One pair of wires can carry data for several chips.
- Real sensors have errors that your code must measure.
- Feedback lets a robot correct itself instead of guessing.

!!! mascot-celebration "You Did It!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    Your robot can now sense its world and share what it feels. Great
    engineering, makers!
