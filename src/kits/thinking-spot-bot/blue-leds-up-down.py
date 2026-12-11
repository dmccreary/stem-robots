# Bounce a light up and down the blue GPIO status LEDs.
#
# The Maker Pi RP2040 has a blue LED on 13 of its GPIO pins. Most of those
# pins are busy on this robot, so this uses only the free ones in config.py.

from machine import Pin
from utime import sleep
import config

DELAY = 0.05   # seconds each LED stays on

leds = [Pin(pin, Pin.OUT) for pin in config.BLUE_LED_PINS]

def flash(led):
    led.on()
    sleep(DELAY)
    led.off()

def main():
    while True:
        # up the row
        for i in range(len(leds)):
            flash(leds[i])
        # and back down, skipping both end LEDs so they don't flash twice
        for i in range(len(leds) - 2, 0, -1):
            flash(leds[i])

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    for led in leds:
        led.off()
