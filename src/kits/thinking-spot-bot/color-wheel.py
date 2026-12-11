# Fade both NeoPixels smoothly around the color wheel.

from machine import Pin
from utime import sleep
from neopixel import NeoPixel   # built into MicroPython
import config

NEOPIXEL_BRIGHTNESS = 100   # 1 to 255

# the built-in driver sends the colors in the GRB order these LEDs expect,
# so we always give it (red, green, blue)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)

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

def set_color(color):
    # Show one color on every NeoPixel. The built-in driver has no
    # brightness setting, so we dim each part of the color ourselves.
    red, green, blue = color
    dimmed = (red * NEOPIXEL_BRIGHTNESS // 255,
              green * NEOPIXEL_BRIGHTNESS // 255,
              blue * NEOPIXEL_BRIGHTNESS // 255)
    for i in range(config.NUMBER_NEOPIXELS):
        strip[i] = dimmed
    strip.write()   # nothing changes on the LEDs until we call write()

def main():
    position = 0
    while True:
        set_color(wheel(position))
        position = (position + 1) % 256
        sleep(0.01)

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    set_color((0, 0, 0))   # all off
