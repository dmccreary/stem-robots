# Lesson 10: calibrate the compass.
# Magnets in the motors add a fixed push to every magnetometer reading. When
# the robot turns in a circle, the readings should circle around zero. They
# circle around the push instead, so we find the center and subtract it.
# Press button GP20, then turn the robot slowly on one spot, two full circles.
NAME = "10-calibrate-compass.py"
VERSION = "2.1"
print("{} v{}".format(NAME, VERSION))

import json
import math
import time
import config
from lsm303dlhc import LSM303DLHC
from robot import wait_for_button

MIN_SECONDS = 20      # keep reading at least this long
MAX_SECONDS = 90      # give up after this long
SLICES = 12           # the circle is split into 12 slices, like a clock

compass = LSM303DLHC(config.init_i2c(), config.ACCEL_I2C_ADDRESS, config.MAG_I2C_ADDRESS)
oled = config.init_display()


def show(line1, line2="", line3=""):
    print(line1, line2, line3)
    oled.fill(0)
    oled.text(line1, 0, 8)
    oled.text(line2, 0, 24)
    oled.text(line3, 0, 40)
    oled.show()


def fit(xs, ys):
    """Return the center, the size, and how many slices of the circle we saw."""
    x_offset = (max(xs) + min(xs)) / 2
    y_offset = (max(ys) + min(ys)) / 2
    x_radius = (max(xs) - min(xs)) / 2
    y_radius = (max(ys) - min(ys)) / 2
    seen = set()
    if x_radius > 0.05 and y_radius > 0.05:
        for x, y in zip(xs, ys):
            angle = math.atan2((y - y_offset) / y_radius, (x - x_offset) / x_radius)
            seen.add(int((angle + math.pi) / (2 * math.pi) * SLICES) % SLICES)
    return x_offset, y_offset, x_radius, y_radius, len(seen)


show("Press GP20,", "then turn me", "two circles")
wait_for_button()

xs = []
ys = []
slices = 0
start = time.ticks_ms()
while True:
    seconds = time.ticks_diff(time.ticks_ms(), start) // 1000
    if seconds >= MAX_SECONDS or (seconds >= MIN_SECONDS and slices == SLICES):
        break
    x, y, z = compass.read_mag_gauss()
    if abs(x) < 2 and abs(y) < 2:      # skip overloaded readings
        xs.append(x)
        ys.append(y)
        if len(xs) % 8 == 0:
            slices = fit(xs, ys)[4]
            show("Keep turning", "Circle: {}/{}".format(slices, SLICES),
                 "Seconds: " + str(seconds))
    time.sleep_ms(70)

x_offset, y_offset, x_radius, y_radius, slices = fit(xs, ys)
round_enough = 0.8 < x_radius / max(y_radius, 0.001) < 1.25

# Keep the readings, so a mentor can see what went wrong.
with open("compass_log.json", "w") as f:
    json.dump({"seconds": seconds, "slices": slices, "x": xs, "y": ys}, f)

# How stretched the circle is: 1.0 is perfectly round.
shape = "{:.2f}".format(x_radius / max(y_radius, 0.001))

if slices < SLICES:
    show("Not saved.", "Circle: {}/{}".format(slices, SLICES), "Turn all around")
elif not round_enough:
    show("Not saved.", "Shape: " + shape, "Move from metal")
else:
    with open("calibration.json", "w") as f:
        json.dump({"x_offset": x_offset, "y_offset": y_offset,
                   "x_radius": x_radius, "y_radius": y_radius}, f)
    print("offset", x_offset, y_offset, "radius", x_radius, y_radius)
    show("Saved!", "Compass is", "calibrated")
