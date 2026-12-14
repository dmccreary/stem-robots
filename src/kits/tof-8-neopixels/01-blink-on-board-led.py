# 01-blink-on-board-led.py
#
# Blink the small green LED on the Pico board itself, once a second.
#
# This is the "hello world" of microcontrollers. Nothing needs to be wired
# up yet. If the LED blinks, your computer can send programs to the Pico
# and the Pico can run them.

from machine import Pin
from time import sleep
import config

led = Pin(config.BUILT_IN_LED_PIN, Pin.OUT)


def main():
    while True:
        led.on()
        print("LED on")
        sleep(0.5)
        led.off()
        print("LED off")
        sleep(0.5)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    led.off()
