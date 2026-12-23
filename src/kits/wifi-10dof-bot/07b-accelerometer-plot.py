# Lesson 7b: graph the accelerometer in Thonny.
# Turn on View > Plotter, run this program, then tip and shake the robot.
# Each line has three raw numbers: X, Y, and Z. About 1000 means 1 g,
# the pull of gravity.
NAME = "07b-accelerometer-plot.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import time
import ustruct
import config
from lsm303dlhc import LSM303DLHC, OUT_X_L_A

i2c = config.init_i2c()
LSM303DLHC(i2c, config.ACCEL_I2C_ADDRESS, config.MAG_I2C_ADDRESS)   # turns the sensor on
time.sleep_ms(100)

try:
    while True:
        data = i2c.readfrom_mem(config.ACCEL_I2C_ADDRESS, OUT_X_L_A, 6)
        x, y, z = ustruct.unpack('<hhh', data)
        print(x >> 4, y >> 4, z >> 4)   # the sensor uses only the top 12 bits
        time.sleep_ms(50)
except KeyboardInterrupt:
    pass
