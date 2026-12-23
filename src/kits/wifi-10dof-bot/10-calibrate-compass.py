# Lesson 10: calibrate the compass.
# Magnets in the motors add a fixed push to every magnetometer reading. When
# the robot turns in a circle, the readings should circle around zero. They
# circle around the push instead, so we find the center and subtract it.
NAME = "10-calibrate-compass.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import json
import math
import time
import config
from lsm303dlhc import LSM303DLHC

SECONDS = 30

compass = LSM303DLHC(config.init_i2c(), config.ACCEL_I2C_ADDRESS, config.MAG_I2C_ADDRESS)
oled = config.init_display()


def show(line1, line2="", line3=""):
    print(line1, line2, line3)
    oled.fill(0)
    oled.text(line1, 0, 8)
    oled.text(line2, 0, 24)
    oled.text(line3, 0, 40)
    oled.show()


for count in (3, 2, 1):
    show("Keep it level", "Get ready to", "turn... " + str(count))
    time.sleep(1)

xs = []
ys = []
start = time.ticks_ms()
while time.ticks_diff(time.ticks_ms(), start) < SECONDS * 1000:
    x, y, z = compass.read_mag_gauss()
    if abs(x) < 2 and abs(y) < 2:      # skip overloaded readings
        xs.append(x)
        ys.append(y)
    left = SECONDS - time.ticks_diff(time.ticks_ms(), start) // 1000
    if len(xs) % 5 == 0:
        show("Turn slowly in", "a full circle", "Seconds: " + str(left))
    time.sleep_ms(70)

x_offset = (max(xs) + min(xs)) / 2
y_offset = (max(ys) + min(ys)) / 2
x_radius = (max(xs) - min(xs)) / 2
y_radius = (max(ys) - min(ys)) / 2

# A full turn visits all four quarters of the circle.
quarters = set((x > x_offset, y > y_offset) for x, y in zip(xs, ys))

if len(quarters) < 4 or min(x_radius, y_radius) < 0.05:
    show("Not enough turn", "Nothing saved.", "Try again.")
else:
    with open("calibration.json", "w") as f:
        json.dump({"x_offset": x_offset, "y_offset": y_offset,
                   "x_radius": x_radius, "y_radius": y_radius}, f)
    print("offset", x_offset, y_offset, "radius", x_radius, y_radius)
    show("Saved!", "Compass is", "calibrated")
