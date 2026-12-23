# Lesson 1: blink the small light on the Pico W.
NAME = "01-blink-onboard-led.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

from machine import Pin
import time

led = Pin("LED", Pin.OUT)   # the Pico W's onboard light

while True:
    led.on()
    time.sleep(0.5)         # wait half a second
    led.off()
    time.sleep(0.5)
