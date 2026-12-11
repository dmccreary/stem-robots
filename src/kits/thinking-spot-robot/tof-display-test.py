# Test the time-of-flight distance sensor: print each reading and show it
# on the OLED display. Move your hand in front of the sensor to see it change.

from machine import Pin, I2C
from utime import sleep
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
oled = config.init_display()
tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
tof.start()   # measure all the time, so each read() is quick

def main():
    while True:
        # read once, so the console and the screen show the same number
        distance = tof.read()   # millimeters
        print(distance)
        oled.fill(0)
        oled.text("Thinking Spot", 0, 0)
        oled.text("Distance:", 0, 20)
        oled.text(str(distance) + " mm", 0, 34)
        oled.show()
        sleep(0.05)

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    tof.stop()
    oled.fill(0)
    oled.show()
