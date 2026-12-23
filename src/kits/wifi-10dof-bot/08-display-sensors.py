# Lesson 8: show live sensor readings on the OLED display.
NAME = "08-display-sensors.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import config
from robot import Sensors

sensors = Sensors()
oled = config.init_display()

try:
    while True:
        r = sensors.read()
        oled.fill(0)
        oled.text("10-DOF Sensor", 0, 0)
        oled.text("Head:  {:6.0f}".format(r["heading"]), 0, 14)
        oled.text("Pitch: {:6.1f}".format(r["pitch"]), 0, 24)
        oled.text("Roll:  {:6.1f}".format(r["roll"]), 0, 34)
        oled.text("Temp:  {:6.1f} C".format(r["temperature"]), 0, 44)
        oled.text("hPa:   {:6.1f}".format(r["pressure"]), 0, 54)
        oled.show()
        time.sleep_ms(200)
except KeyboardInterrupt:
    oled.fill(0)
    oled.show()
