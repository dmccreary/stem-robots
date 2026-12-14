# Hardware configuration for the Time-of-Flight NeoPixel kit
#
# A Raspberry Pi Pico on a breadboard with:
#   - a VL53L0X time-of-flight distance sensor on I2C (GP12 and GP13)
#   - a strip of 8 NeoPixels on GP0
#   - two momentary push buttons on GP14 and GP15
#
# Every program in this folder imports this file instead of repeating pin
# numbers, so the wiring is described in exactly one place. If you move a
# wire, change the number here and every program follows along.

# ---------------------------------------------------------------------------
# Onboard LED
# ---------------------------------------------------------------------------
# "LED" is MicroPython's name for the small LED on the Pico board itself.
# It works on a plain Pico (where the LED is wired to GP25) and on a Pico W
# (where the LED hangs off the WiFi chip instead).
BUILT_IN_LED_PIN = "LED"

# ---------------------------------------------------------------------------
# NeoPixel strip (8 pixels on GP0)
# ---------------------------------------------------------------------------
# Programs drive the strip with MicroPython's built-in neopixel module and
# always give colors as (red, green, blue), each from 0 to 255.
NEOPIXEL_PIN = 0
NUMBER_PIXELS = 8

# ---------------------------------------------------------------------------
# Mode buttons (momentary push buttons on GP14 and GP15)
# ---------------------------------------------------------------------------
# Each button connects its pin to GND when you press it. The programs turn
# on the Pico's internal pull-up resistor, so a pin reads 1 while the button
# is up and 0 while it is pressed.
NEXT_BUTTON_PIN = 14       # go to the next display mode
PREVIOUS_BUTTON_PIN = 15   # go back to the previous display mode

# ---------------------------------------------------------------------------
# I2C bus 0 - VL53L0X time-of-flight distance sensor
# ---------------------------------------------------------------------------
# The RP2040 chip only lets I2C bus 0 use GP12 as SDA (data) and GP13 as
# SCL (clock), not the other way around. 02-probe.py checks the wiring.
I2C_BUS = 0
I2C_SDA_PIN = 12
I2C_SCL_PIN = 13
I2C_FREQUENCY = 400000
TOF_I2C_ADDRESS = 0x29   # every VL53L0X starts at this address (41)

# ---------------------------------------------------------------------------
# Distance calibration (the sensor reads in millimeters)
# ---------------------------------------------------------------------------
# Even with a finger touching it, the sensor reports a small positive
# distance. That reading is the sensor's "zero point". 07-calibrate-tof-sensor.py
# measures your sensor's zero point and saves it in TOF_CALIBRATION_FILE on
# the Pico. Programs use that saved value, and fall back to this number
# only if the file isn't there yet.
TOF_ZERO_DISTANCE = 30
TOF_CALIBRATION_FILE = "calibration.json"

# The farthest distance (in mm, after taking away the zero point) that the
# programs show on the strip. A hand farther away than this counts as
# "nothing in range".
TOF_MAX_DISTANCE = 500

# A raw reading this big or bigger means the sensor saw nothing at all.
# (With nothing in front of it, the VL53L0X reports about 8190.)
# Once in a while it reports 0 instead, which is a glitch, so the programs
# treat a raw 0 as "no reading" too.
TOF_NO_TARGET = 8000
