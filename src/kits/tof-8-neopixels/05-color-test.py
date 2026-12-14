# 05-color-test.py
#
# Check that all 8 pixels work by drawing a rainbow on pixels 0 to 7.
#
# First the pixels light up one at a time, and the console prints each
# pixel's number and color. If a pixel stays dark, every pixel after it
# usually goes dark too, because each pixel passes the data along to the
# next one. The first dark pixel (or the wire just before it) is the problem.
#
# Then the rainbow slides along the strip forever. Every pixel takes a turn
# at every color, which checks the red, green and blue LEDs inside it.

from machine import Pin
from neopixel import NeoPixel
from time import sleep
import config

strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)

OFF = (0, 0, 0)
# Eight rainbow colors, one for each pixel. These are about half power,
# which is plenty bright and keeps the strip from drawing too much current.
RAINBOW = [
    ("red", (128, 0, 0)),
    ("orange", (128, 32, 0)),
    ("yellow", (128, 96, 0)),
    ("green", (0, 128, 0)),
    ("cyan", (0, 96, 96)),
    ("blue", (0, 0, 128)),
    ("indigo", (40, 0, 128)),
    ("violet", (96, 0, 96)),
]


def main():
    strip.fill(OFF)
    strip.write()

    # Light the pixels one at a time
    for i in range(config.NUMBER_PIXELS):
        name, color = RAINBOW[i]
        strip[i] = color
        strip.write()
        print("pixel", i, name)
        sleep(0.5)

    print("All 8 pixels lit. Now the rainbow slides along the strip.")
    print("Press Ctrl+C to stop.")
    shift = 0
    while True:
        shift = (shift + 1) % config.NUMBER_PIXELS
        for i in range(config.NUMBER_PIXELS):
            name, color = RAINBOW[(i + shift) % config.NUMBER_PIXELS]
            strip[i] = color
        strip.write()
        sleep(0.5)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    strip.fill(OFF)
    strip.write()
