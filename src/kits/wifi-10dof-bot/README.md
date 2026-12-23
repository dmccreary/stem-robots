# WiFi 10-DOF Bot

A Raspberry Pi Pico W on a Cytron Robo Pico board, with a 128x64 OLED display
and a 10-DOF sensor. Student guide: `docs/kits/wifi-10dof-bot/index.md`.

## Wiring

| Part | Pin on part | Robo Pico pin |
|------|-------------|---------------|
| Display | SCL / SDA / RES / DC / CS | GP2 / GP3 / GP4 / GP5 / GP6 |
| Display | GND | GND |
| 10-DOF sensor | SDA / SCL | GP16 / GP17 (Grove 4) |
| Distance sensor (VL53L0X) | SDA / SCL | GP26 / GP27 (Grove 6) |

## Files

| File | What it teaches |
|------|-----------------|
| `01-blink-onboard-led.py` | Running a first program |
| `02-probe.py` | Finding and identifying sensor chips |
| `03-display-test.py` | Writing "Hello World!" on the OLED |
| `04-button-and-sound.py` | Button input and sound |
| `05-neopixel-colors.py` | Mixing colors |
| `06-distance.py` | Measuring distance with time of flight |
| `07-sensor-stream.py` | Reading the motion sensor |
| `07b-accelerometer-plot.py` | Graphing the accelerometer in the Thonny Plotter |
| `07c-turn-plot.py` | Graphing the angle turned, using the compass |
| `08-display-sensors.py` | Showing readings on the display |
| `09-motor-test.py` | Driving the motors (press GP20 to start) |
| `10-calibrate-compass.py` | Removing the motors' magnetic pull from the compass |
| `11-turn-90-degrees.py` | Feedback control with the compass (press GP20) |
| `12-collision-avoidance.py` | Driving and avoiding obstacles (press GP20) |
| `13-web-dashboard.py` | A web page served over Wi-Fi |
| `main.py` | Level, compass, and distance screen that runs at power-up |
| `robot.py`, `config.py` | Shared code and pin settings |

Every program prints its name and version first. Raise `VERSION` when you change
a program. When asking for help, run `02-probe.py` and copy all of its output.

Upload everything with `./upload-code.sh`. For Wi-Fi, copy
`secrets_template.py` to `secrets.py` and edit it.

## For Instructors and Mentors

- **Program stops when a button is pressed:** the student probably pressed **RS**
  (reset) instead of **GP20**. Put a sticker or paint dot on GP20 before class.
- **Check motors before code:** hold the Robo Pico's M1A, M1B, M2A and M2B test
  buttons. A wheel that does not spin points to wiring or battery, not code.
- **Distance is not zero when touching:** set `TOF_ZERO_MM` in `config.py` to
  the reading you get, in millimeters, with a finger on the sensor.
- **Screen stays blank:** unplug USB and switch off the battery for 10 seconds,
  then power up again. If it is still blank, reseat the display wires,
  including the power wire.
- **`ENODEV` or `EIO` sensor errors:** check the Grove 4 cable. Also keep
  `MISO_PIN` in `config.py`. Without it, the display takes over GP16, the
  sensor data line.
- **Wi-Fi fails:** the Pico W only joins 2.4 GHz networks. Check the name and
  password in `secrets.py`. School networks with a sign-in page will not work.
- **Turn rate barely changes when the robot spins:** some sensor boards have a
  gyroscope that does not work, even though the probe finds it. The labs use the
  compass for turning, so they still work.
- **Heading looks wrong:** run `10-calibrate-compass.py`. Keep the robot level,
  away from laptops, monitors and steel. A nearby monitor or laptop can make
  readings wrong even after a good calibration. The heading is not tilt-corrected.
- **Level dot or turns go the wrong way:** the results depend on how the sensor
  is mounted. Mount it flat, component side up.
- **Motors do not move:** USB power is not enough. Switch on the motor battery.
