# 08-display-dist-test.py
#
# Show how far your hand is from the sensor by lighting one pixel.
#
#   GREEN pixel - the sensor sees your hand. Pixel 0 means touching the
#                 sensor, pixel 7 means near the farthest distance shown.
#   RED pixel 7 - nothing is in range (your hand is gone, or too far away).
#
# The scale is non-linear. Splitting 0-500 mm into 8 equal steps would give
# every pixel 62 mm, and close to the sensor (where your hand moves the
# most) you'd hardly see the dot move. Instead the program uses a square
# root, which makes the steps small near the sensor and big far away:
#
#     pixel = 8 x square root of (distance / max distance)
#
# The program prints the distance range for each pixel when it starts.

from machine import Pin, I2C
from neopixel import NeoPixel
from time import sleep
from math import sqrt
import json
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)

NUMBER_PIXELS = config.NUMBER_PIXELS
MAX_DISTANCE = config.TOF_MAX_DISTANCE
GREEN = (0, 128, 0)
RED = (128, 0, 0)
OFF = (0, 0, 0)


def load_zero_distance():
    # Use the zero point that 07-calibrate-tof-sensor.py saved, if it's there
    try:
        with open(config.TOF_CALIBRATION_FILE) as f:
            zero = json.load(f)["zero_distance"]
        print("Zero point from", config.TOF_CALIBRATION_FILE + ":", zero, "mm")
        return zero
    except (OSError, ValueError, KeyError):
        print("No calibration yet, so the zero point is", config.TOF_ZERO_DISTANCE,
              "mm. Run 07-calibrate-tof-sensor.py to measure yours.")
        return config.TOF_ZERO_DISTANCE


def distance_to_pixel(distance):
    pixel = int(NUMBER_PIXELS * sqrt(distance / MAX_DISTANCE))
    # a hand at exactly MAX_DISTANCE would give pixel 8, one past the end
    return min(pixel, NUMBER_PIXELS - 1)


def print_scale():
    print("Pixel  Distance")
    for pixel in range(NUMBER_PIXELS):
        # the square root scale run backwards: distance = max x (pixel / 8)^2
        near = int(MAX_DISTANCE * (pixel / NUMBER_PIXELS) ** 2)
        far = int(MAX_DISTANCE * ((pixel + 1) / NUMBER_PIXELS) ** 2)
        print("  {}    {:3d} to {:3d} mm".format(pixel, near, far))


def main():
    zero_distance = load_zero_distance()
    print_scale()
    tof.start()
    while True:
        raw = tof.read()
        distance = raw - zero_distance   # millimeters from the sensor's face
        if distance < 0:
            distance = 0   # a little closer than the zero point is still 0

        strip.fill(OFF)
        # a raw 0 is a glitch and 8190 means nothing is there: neither is real
        if raw == 0 or raw >= config.TOF_NO_TARGET or distance > MAX_DISTANCE:
            strip[NUMBER_PIXELS - 1] = RED
            print("raw:", raw, "  nothing in range")
        else:
            pixel = distance_to_pixel(distance)
            strip[pixel] = GREEN
            print("raw:", raw, "  distance:", distance, "mm  pixel:", pixel)
        strip.write()
        sleep(0.05)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    tof.stop()
    strip.fill(OFF)
    strip.write()
