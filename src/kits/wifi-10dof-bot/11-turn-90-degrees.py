# Lesson 11: use the compass to turn 90 degrees to the right.
# First calibrate the compass with lesson 10. Then put the robot on the
# floor and press button GP20.
NAME = "11-turn-90-degrees.py"
VERSION = "2.0"
print("{} v{}".format(NAME, VERSION))

import os
import time
from robot import Sensors, Motors, wait_for_button, angle_change

TARGET_DEGREES = 90
CLOSE_ENOUGH = 5    # stop when this close to the target
MAX_STEPS = 40      # give up after this many bursts

if "calibration.json" not in os.listdir():
    print("Warning: run lesson 10 first, or the turn will be wrong.")

sensors = Sensors()
motors = Motors()


def steady_heading():
    """Stop, let the robot settle, then read the compass."""
    motors.stop()           # the running motors disturb the compass
    time.sleep_ms(250)
    return sensors.heading()


try:
    print("Put the robot on the floor, then press GP20")
    wait_for_button()

    turned = 0
    last = steady_heading()
    for step in range(MAX_STEPS):
        # Measure, compare with the goal, then nudge. This is feedback.
        if turned >= TARGET_DEGREES - CLOSE_ENOUGH:
            break
        motors.turn_right()
        time.sleep_ms(150)
        heading = steady_heading()
        turned += angle_change(last, heading)
        last = heading
        print("Turned {:.0f} degrees".format(turned))
    else:
        print("Gave up. Is the battery switched on?")
finally:
    motors.stop()
