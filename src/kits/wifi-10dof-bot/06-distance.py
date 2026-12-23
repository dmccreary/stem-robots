# Lesson 6: measure distance with the time-of-flight sensor.
NAME = "06-distance.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import config

sensor = config.init_distance()
oled = config.init_display()

try:
    while True:
        millimeters = sensor.read()
        if millimeters <= config.TOF_MAX_MM:
            text = "{:.1f} cm".format(max(0, millimeters - config.TOF_ZERO_MM) / 10)
        else:
            text = "out of range"
        print(text)
        oled.fill(0)
        oled.text("Distance", 0, 16)
        oled.text(text, 0, 32)
        oled.show()
        time.sleep_ms(250)
except KeyboardInterrupt:
    print("Stopped")
finally:
    sensor.stop()
