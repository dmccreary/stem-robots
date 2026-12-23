# Lesson 7: print live sensor readings. Press Ctrl-C to stop.
NAME = "07-sensor-stream.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import time
from robot import Sensors, temperature_text

sensors = Sensors()

try:
    while True:
        r = sensors.read()
        print("pitch {pitch:6.1f}  roll {roll:6.1f}  heading {heading:5.1f}  "
              "turn {turn_rate:6.1f}  temp {temp}  "
              "pressure {pressure:6.1f} hPa".format(temp=temperature_text(r["temperature"]), **r))
        time.sleep_ms(500)
except KeyboardInterrupt:
    print("Stopped")
