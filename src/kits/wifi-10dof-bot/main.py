# Runs at power-up: a level, compass, and distance screen. It never moves the motors.
NAME = "main.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import math
import time
import config
from robot import Sensors

oled = config.init_display()
sensors = Sensors()


def smooth(old, new):
    """Move a little way from the old value toward the new one."""
    return old + 0.2 * (new - old)


r = sensors.read()
roll, pitch = r["roll"], r["pitch"]
# Angles wrap around from 359 back to 0, so we smooth the heading's x and y
# parts instead of the angle itself.
east = math.sin(math.radians(r["heading"]))
north = math.cos(math.radians(r["heading"]))
last_draw = time.ticks_ms()

try:
    while True:
        r = sensors.read()
        roll = smooth(roll, r["roll"])
        pitch = smooth(pitch, r["pitch"])
        east = smooth(east, math.sin(math.radians(r["heading"])))
        north = smooth(north, math.cos(math.radians(r["heading"])))
        time.sleep_ms(30)
        # Read often, but redraw only 4 times a second so the screen is calm.
        if time.ticks_diff(time.ticks_ms(), last_draw) < 250:
            continue
        last_draw = time.ticks_ms()
        heading = math.degrees(math.atan2(east, north)) % 360

        oled.fill(0)
        # Left: a bubble level. The dot moves as you tip the robot.
        oled.rect(0, 0, 64, 64, 1)
        oled.hline(27, 32, 11, 1)
        oled.vline(32, 27, 11, 1)
        x = 32 + max(-28, min(28, round(roll)))
        y = 32 + max(-28, min(28, round(pitch)))
        oled.fill_rect(x - 2, y - 2, 5, 5, 1)
        # Right: a compass dial with north at the top. The needle shows which way
        # the robot is facing: up is north, right east, down south, left west.
        angle = math.radians(heading)
        oled.line(96, 24, 96 + round(20 * math.sin(angle)), 24 - round(20 * math.cos(angle)), 1)
        oled.text("N", 92, 0)
        oled.text("{:3.0f} deg".format(heading), 68, 44)
        distance = r["distance"]
        oled.text("{:3.0f} cm".format(distance) if distance >= 0 else "--- cm", 68, 55)
        oled.show()
except KeyboardInterrupt:
    oled.fill(0)
    oled.show()
