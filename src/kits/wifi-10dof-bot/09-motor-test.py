# Lesson 9: check the motors. Lift the robot so the wheels are off the table,
# then press button GP20.
NAME = "09-motor-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
from robot import Motors, wait_for_button

motors = Motors()
try:
    print("Wheels off the table, then press GP20")
    wait_for_button()
    for name, move in (("forward", motors.forward),
                       ("turn right", motors.turn_right),
                       ("turn left", motors.turn_left)):
        print(name)
        move()
        time.sleep(1)
        motors.stop()
        time.sleep(1)
finally:
    motors.stop()  # always stop the motors, even after an error
