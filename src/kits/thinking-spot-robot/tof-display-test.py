# Test program for VL53L0X
import time
from machine import Pin, I2C
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)

oled = config.init_display()

tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)

tof.start()
while True:
    tof.read()
    print(tof.read())
    oled.fill(0)
    oled.text("Thinking Spot", 0, 0)
    oled.text("P1:", 0, 20)
    oled.text(str(tof.read()), 40, 20)
    oled.show()
    time.sleep(0.05)

# tof.stop()
