# Lesson 11: use the gyroscope to turn exactly 90 degrees.
# Put the robot on the floor and press button GP20. Keep it still for the
# first second while it measures the gyro's error.
NAME = "11-turn-90-degrees.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from robot import Sensors, Motors, wait_for_button

TARGET_DEGREES = 90
TIMEOUT_MS = 5000   # give up if the robot is not turning

sensors = Sensors()
motors = Motors()
try:
    print("Put the robot on the floor, then press GP20")
    wait_for_button()

    # A still gyro does not read exactly zero. Measure that error (the bias).
    bias = 0
    for i in range(100):
        bias += sensors.gyro.read_dps()[2]
        time.sleep_ms(10)
    bias /= 100

    # Add up (turn speed x time) to get the angle we have turned.
    angle = 0
    start = last = time.ticks_us()
    motors.turn_right()
    while abs(angle) < TARGET_DEGREES:
        rate = sensors.gyro.read_dps()[2] - bias
        now = time.ticks_us()
        angle += rate * time.ticks_diff(now, last) / 1000000
        last = now
        if time.ticks_diff(now, start) > TIMEOUT_MS * 1000:
            print("Timed out. Is the battery switched on?")
            break
        time.sleep_ms(5)
    motors.stop()
    print("Turned {:.0f} degrees".format(abs(angle)))
finally:
    motors.stop()
