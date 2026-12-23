# Lesson 7: print live sensor readings. Press Ctrl-C to stop.
NAME = "07-sensor-stream.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from robot import Sensors

sensors = Sensors()

try:
    while True:
        r = sensors.read()
        print("pitch {pitch:6.1f}  roll {roll:6.1f}  heading {heading:5.1f}  "
              "turn {turn_rate:6.1f}  temp {temperature:4.1f} C  "
              "pressure {pressure:6.1f} hPa".format(**r))
        time.sleep_ms(500)
except KeyboardInterrupt:
    print("Stopped")
