# 07-calibrate-tof-sensor.py
#
# Measure your sensor's zero point and save it on the Pico.
#
# Even with a finger touching it, a VL53L0X reports a small distance, not 0,
# and every sensor's leftover is a little different. That leftover is the
# sensor's "zero point". The programs that come next take it away from
# every reading, so touching the sensor really does mean 0 mm.
#
# How to calibrate:
#   1. Run this program. A blue bar starts filling the strip. You have until
#      it's full (10 seconds).
#   2. Hold a finger about 10 cm above the sensor, then slowly lower it
#      until it touches the sensor. Keep it there until the bar is full.
#   3. The strip flashes GREEN and the zero point is saved in
#      calibration.json on the Pico. If it flashes RED, your finger never
#      got close enough. Run the program again.
#
# upload-code.sh never overwrites calibration.json, so you only need to
# calibrate once per sensor.

from machine import Pin, I2C
from neopixel import NeoPixel
from time import sleep, ticks_ms, ticks_diff
import json
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)

CALIBRATION_SECONDS = 10
# A single reading can jump around by a few millimeters, so the program
# averages the last few readings and keeps the smallest average.
READINGS_TO_AVERAGE = 4
# If the smallest distance seen is bigger than this, the finger never
# touched the sensor, so the program doesn't save it.
TOUCH_LIMIT = 150

BLUE = (0, 0, 64)
GREEN = (0, 128, 0)
RED = (128, 0, 0)
OFF = (0, 0, 0)


def show_progress(fraction):
    # Fill the strip with blue from pixel 0 as time runs out
    lit = int(fraction * config.NUMBER_PIXELS)
    for i in range(config.NUMBER_PIXELS):
        strip[i] = BLUE if i < lit else OFF
    strip.write()


def flash(color):
    for _ in range(3):
        strip.fill(color)
        strip.write()
        sleep(0.3)
        strip.fill(OFF)
        strip.write()
        sleep(0.2)
    strip.fill(color)
    strip.write()


def measure_zero_point():
    recent = []        # the last few readings
    smallest = 99999   # bigger than any real average
    start = ticks_ms()
    while True:
        elapsed_ms = ticks_diff(ticks_ms(), start)
        if elapsed_ms >= CALIBRATION_SECONDS * 1000:
            return smallest
        show_progress(elapsed_ms / (CALIBRATION_SECONDS * 1000))

        raw = tof.read()
        if raw == 0 or raw >= config.TOF_NO_TARGET:
            recent = []   # no real reading (a 0 glitch, or nothing there): start over
            continue
        recent.append(raw)
        if len(recent) > READINGS_TO_AVERAGE:
            recent.pop(0)   # forget the oldest reading
        if len(recent) == READINGS_TO_AVERAGE:
            average = sum(recent) // READINGS_TO_AVERAGE
            if average < smallest:
                smallest = average
            print("raw:", raw, "mm   average:", average, "mm   smallest:", smallest, "mm")


def main():
    print("Hold a finger about 10 cm above the sensor, then slowly lower it")
    print("until it touches. Keep touching until the blue bar is full.")
    tof.start()
    zero_point = measure_zero_point()

    if zero_point > TOUCH_LIMIT:
        print("The closest reading was", zero_point, "mm, which is too far away")
        print("for a finger touching the sensor. Nothing was saved. Try again.")
        flash(RED)
        return

    with open(config.TOF_CALIBRATION_FILE, "w") as f:
        json.dump({"zero_distance": zero_point}, f)
    print("Zero point:", zero_point, "mm")
    print("Saved in", config.TOF_CALIBRATION_FILE)
    flash(GREEN)


try:
    main()
except KeyboardInterrupt:
    print("Stopped. Nothing was saved.")
finally:
    tof.stop()
    sleep(1)   # leave the green or red showing for a moment
    strip.fill(OFF)
    strip.write()
