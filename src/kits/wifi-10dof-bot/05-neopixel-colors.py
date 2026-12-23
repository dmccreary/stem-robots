# Lesson 5: change the colors of the two NeoPixel lights.
NAME = "05-neopixel-colors.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

from machine import Pin
from neopixel import NeoPixel
import time
import config

pixels = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)

# Each color is (red, green, blue). Small numbers keep the lights gentle.
COLORS = [(40, 0, 0), (0, 40, 0), (0, 0, 40), (30, 30, 0), (30, 0, 30)]

try:
    while True:
        for color in COLORS:
            for i in range(config.NUMBER_NEOPIXELS):
                pixels[i] = color
            pixels.write()          # send the colors to the lights
            time.sleep(0.5)
finally:
    pixels.fill((0, 0, 0))          # lights off when you stop
    pixels.write()
