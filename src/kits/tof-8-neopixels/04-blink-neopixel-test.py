# 04-blink-neopixel-test.py
#
# Blink the first NeoPixel on the strip, strip[0], red every half second.
#
# The pixels are numbered from 0, starting at the end of the strip where
# the data wire (DIN) comes in from GP0. If pixel 0 blinks, the strip's
# power, ground and data wires are all connected correctly.

from machine import Pin
from neopixel import NeoPixel
from time import sleep
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)

RED = (255, 0, 0)
OFF = (0, 0, 0)


def main():
    # A strip remembers its last colors, so clear anything an earlier
    # program left behind.
    strip.fill(OFF)
    strip.write()
    while True:
        strip[0] = RED
        strip.write()   # nothing changes on the strip until you write()
        sleep(0.5)
        strip[0] = OFF
        strip.write()
        sleep(0.5)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    strip.fill(OFF)
    strip.write()
