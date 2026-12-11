# Fade both NeoPixels smoothly around the color wheel.

from utime import sleep
from neopixel import Neopixel
import config

strip = Neopixel(config.NUMBER_NEOPIXELS, config.NEOPIXEL_STATE_MACHINE,
                 config.NEOPIXEL_PIN, config.NEOPIXEL_COLOR_ORDER)
strip.brightness(100)

def wheel(position):
    # Turn a number from 0 to 255 into a color.
    # The colors go red -> green -> blue -> back to red.
    if position < 85:
        return (255 - position * 3, position * 3, 0)
    if position < 170:
        position -= 85
        return (0, 255 - position * 3, position * 3)
    position -= 170
    return (position * 3, 0, 255 - position * 3)

def main():
    position = 0
    while True:
        strip.fill(wheel(position))
        strip.show()
        position = (position + 1) % 256
        sleep(0.01)

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    strip.fill((0, 0, 0))
    strip.show()
