# 06-tof-test.py
#
# Print the time-of-flight sensor's raw distance readings to the console.
#
# The VL53L0X sends out a tiny pulse of invisible infrared light and times
# how long it takes to bounce back. It reports the distance in millimeters
# (10 mm = 1 cm). Move your hand up and down above the sensor and watch the
# numbers change.
#
# Things to notice:
#   - Even with a finger touching the sensor, the number isn't 0. That
#     small leftover is the sensor's "zero point". 07-calibrate-tof-sensor.py
#     measures it.
#   - With nothing in front of it, the sensor reports about 8190. That
#     means "I didn't see anything", not a real distance.
#   - Once in a while, with nothing in front of it, the sensor reports 0.
#     That's a glitch, not a real distance either.
#
# The program remembers the lowest real reading it sees, skipping the 0s
# and the 8190s. Touch the sensor with a finger, then press Ctrl+C: it
# prints that lowest reading as it stops.
#
# Tip: in Thonny, open View > Plotter to see the readings as a graph.

from machine import Pin, I2C
from time import sleep
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)

lowest = None   # no readings yet


def main():
    global lowest
    tof.start()   # measure all the time, so each read() is quick
    while True:
        distance = tof.read()   # millimeters
        print(distance)
        # Skip the 0 glitches and the "nothing in front of the sensor"
        # readings: neither one is a real distance
        if 0 < distance < config.TOF_NO_TARGET:
            if lowest is None or distance < lowest:
                lowest = distance
        sleep(0.05)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    tof.stop()
    if lowest is None:
        print("The sensor never saw anything in front of it.")
    else:
        print("Lowest reading:", lowest, "mm")
        print("This is useful for zero calibration")
