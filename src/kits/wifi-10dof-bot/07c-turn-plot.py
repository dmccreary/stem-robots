# Lesson 7c: graph how far the robot has turned, using the compass.
# 1. In Thonny, choose View > Plotter.
# 2. Run this program.
# 3. Turn the robot on a flat table. Right goes up, left goes down.
# Press button GP20 to set the angle back to zero.
NAME = "07c-turn-plot.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

from machine import Pin
import time
import config
from robot import Sensors, angle_change

sensors = Sensors()
button = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)

turned = 0
last = sensors.heading()
try:
    while True:
        heading = sensors.heading()
        change = angle_change(last, heading)
        if abs(change) > 2:        # ignore tiny wobbles
            turned += change
            last = heading
        if button.value() == 0:
            turned = 0
        # The 180 and -180 lines never move, so the graph keeps the same scale.
        print("top: 180 turned: {} bottom: -180".format(round(turned)))
        time.sleep_ms(100)
except KeyboardInterrupt:
    pass
