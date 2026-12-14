# 10-demo.py
#
# A hands-free demo. The strip shows all eight display modes from
# 09-mode.py one after another, about 5 seconds each, then starts over.
# Every mode still follows your hand, so wave at the sensor as they go by.
#
# At the start of each mode, one white pixel lights up for a second to show
# the mode number: pixel 0 means mode 0, pixel 7 means mode 7.
#
#   Mode  Name           What your hand's distance changes
#   ----  -------------  ---------------------------------------
#    0    Moving dot     where one dot sits on the strip
#    1    Color change   the color of the whole strip
#    2    Rainbow glow   how bright a rainbow glows
#    3    Heat map       how far a green-to-red bar reaches
#    4    Closing gap    how close two dots slide to each other
#    5    Scanner        how fast a dot bounces back and forth
#    6    Sparkle        how many pixels twinkle
#    7    Heartbeat      how fast the strip beats
#
# The mode functions are copied from 09-mode.py, so this program runs on its
# own. If you invent a new mode there, copy it here too and add it to MODES.
#
# This program makes a good main.py. The Pico runs main.py by itself every
# time it gets power, so the demo will start with no computer attached:
#     mpremote cp 10-demo.py :main.py

from machine import Pin, I2C
from neopixel import NeoPixel
from time import ticks_ms, ticks_diff
from math import sqrt
import random
import json
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)

NUMBER_PIXELS = config.NUMBER_PIXELS
MAX_DISTANCE = config.TOF_MAX_DISTANCE
BRIGHTNESS = 0.5          # 1.0 is full power; half is bright enough indoors
MODE_NUMBER_MS = 1000     # how long the white mode-number pixel shows
MODE_SECONDS = 5          # how long each mode runs before the next one

OFF = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
MAGENTA = (255, 0, 255)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_zero_distance():
    # Use the zero point that 07-calibrate-tof-sensor.py saved, if it's there
    try:
        with open(config.TOF_CALIBRATION_FILE) as f:
            return json.load(f)["zero_distance"]
    except (OSError, ValueError, KeyError):
        print("No calibration yet. Run 07-calibrate-tof-sensor.py to measure your sensor.")
        return config.TOF_ZERO_DISTANCE


zero_distance = load_zero_distance()


def read_closeness():
    # 0.0 = far away or nothing in range, 1.0 = touching the sensor.
    # The square root is the same non-linear scale as 08-display-dist-test.py:
    # it gives more change near the sensor, where your hand moves the most.
    raw = tof.read()
    distance = raw - zero_distance
    # a raw 0 is a glitch and 8190 means nothing is there: neither is real
    if raw == 0 or raw >= config.TOF_NO_TARGET or distance > MAX_DISTANCE:
        return 0.0
    if distance < 0:
        distance = 0
    return 1.0 - sqrt(distance / MAX_DISTANCE)


def color_wheel(position):
    # Turn a number from 0 to 255 into a color around the rainbow:
    # 0 is red, 85 is green, 170 is blue, and 255 is back to red.
    position = int(position) % 256
    if position < 85:
        return (255 - position * 3, position * 3, 0)
    if position < 170:
        position -= 85
        return (0, 255 - position * 3, position * 3)
    position -= 170
    return (position * 3, 0, 255 - position * 3)


def dim(color, amount):
    # Scale a color by amount (0.0 to 1.0) and by the overall BRIGHTNESS
    level = amount * BRIGHTNESS
    return (int(color[0] * level), int(color[1] * level), int(color[2] * level))


# ---------------------------------------------------------------------------
# The eight display modes. Each one sets every pixel; main() calls write().
# ---------------------------------------------------------------------------

def moving_dot(closeness, now):
    # One dot: pixel 0 when touching, pixel 7 when far. Its color matches
    # its spot on the rainbow, so each position has its own color.
    pixel = min(int((1.0 - closeness) * NUMBER_PIXELS), NUMBER_PIXELS - 1)
    strip.fill(OFF)
    strip[pixel] = dim(color_wheel(pixel * 256 // NUMBER_PIXELS), 1.0)


def color_change(closeness, now):
    # The whole strip is one color: red when far, then around the rainbow
    # through yellow, green and blue to purple when touching.
    strip.fill(dim(color_wheel(closeness * 200), 1.0))


def rainbow_glow(closeness, now):
    # A rainbow that glows faintly when you're far away and brightly when
    # you're close.
    amount = 0.03 + 0.97 * closeness
    for i in range(NUMBER_PIXELS):
        strip[i] = dim(color_wheel(i * 256 // NUMBER_PIXELS), amount)


def heat_map(closeness, now):
    # A bar graph that grows as you get closer. Its pixels go from green
    # (cool) at pixel 0 to red (hot) at pixel 7.
    lit = min(1 + int(closeness * NUMBER_PIXELS), NUMBER_PIXELS)
    for i in range(NUMBER_PIXELS):
        if i < lit:
            red = 255 * i // (NUMBER_PIXELS - 1)
            strip[i] = dim((red, 255 - red, 0), 1.0)
        else:
            strip[i] = OFF


def closing_gap(closeness, now):
    # Two dots start at the two ends and slide toward the middle as you get
    # closer. When they meet in the middle, they both turn white.
    half = NUMBER_PIXELS // 2
    step = min(int(closeness * half), half - 1)
    strip.fill(OFF)
    if step == half - 1:
        strip[step] = dim(WHITE, 0.5)
        strip[NUMBER_PIXELS - 1 - step] = dim(WHITE, 0.5)
    else:
        strip[step] = dim(BLUE, 1.0)
        strip[NUMBER_PIXELS - 1 - step] = dim(MAGENTA, 1.0)


# The scanner remembers where its dot is between calls
scanner_pixel = 0
scanner_direction = 1
scanner_last_step = 0


def scanner(closeness, now):
    # A red dot bounces from end to end. Far away it takes 300 ms per step;
    # touching the sensor it takes only 30 ms.
    global scanner_pixel, scanner_direction, scanner_last_step
    step_ms = int(300 - 270 * closeness)
    if ticks_diff(now, scanner_last_step) >= step_ms:
        scanner_last_step = now
        scanner_pixel += scanner_direction
        if scanner_pixel <= 0 or scanner_pixel >= NUMBER_PIXELS - 1:
            scanner_direction = -scanner_direction   # bounce off the end
    strip.fill(OFF)
    strip[scanner_pixel] = dim(RED, 1.0)
    tail = scanner_pixel - scanner_direction   # a faint tail behind the dot
    if 0 <= tail < NUMBER_PIXELS:
        strip[tail] = dim(RED, 0.15)


def sparkle(closeness, now):
    # Every pixel fades a little each time, and new random-colored sparkles
    # pop up. The closer you are, the more sparkles.
    chance = 0.02 + 0.4 * closeness
    for i in range(NUMBER_PIXELS):
        r, g, b = strip[i]
        strip[i] = (r * 2 // 3, g * 2 // 3, b * 2 // 3)
        if random.random() < chance:
            strip[i] = dim(color_wheel(random.randint(0, 255)), 1.0)


# The heartbeat remembers how far through the current beat it is
heart_phase = 0.0
heart_last_time = 0


def heartbeat(closeness, now):
    # The strip beats "lub-dub" like a heart: 50 beats a minute when you're
    # far away, up to 180 when you touch the sensor.
    global heart_phase, heart_last_time
    beats_per_minute = 50 + 130 * closeness
    elapsed_ms = ticks_diff(now, heart_last_time)
    heart_last_time = now
    # heart_phase goes from 0.0 to 1.0 during each beat, then starts over
    heart_phase = (heart_phase + elapsed_ms * beats_per_minute / 60000) % 1.0
    if heart_phase < 0.12:     # "lub": the strong beat fades out
        level = 1.0 - heart_phase / 0.12
    elif 0.2 <= heart_phase < 0.32:   # "dub": a softer beat right after
        level = 0.6 * (1.0 - (heart_phase - 0.2) / 0.12)
    else:                      # resting until the next beat
        level = 0.0
    strip.fill(dim(RED, 0.04 + 0.96 * level))


MODES = [
    ("Moving dot", moving_dot),
    ("Color change", color_change),
    ("Rainbow glow", rainbow_glow),
    ("Heat map", heat_map),
    ("Closing gap", closing_gap),
    ("Scanner", scanner),
    ("Sparkle", sparkle),
    ("Heartbeat", heartbeat),
]


def show_mode_number(mode):
    # One white pixel: its position is the mode number
    strip.fill(OFF)
    strip[mode] = dim(WHITE, 0.3)


def main():
    tof.start()
    mode = 0
    mode_start = ticks_ms()
    print("Mode", mode, MODES[mode][0])

    while True:
        now = ticks_ms()
        time_in_mode = ticks_diff(now, mode_start)

        # Time for the next mode? After the last mode, go back to mode 0.
        if time_in_mode >= MODE_NUMBER_MS + MODE_SECONDS * 1000:
            mode = (mode + 1) % len(MODES)
            mode_start = now
            time_in_mode = 0
            print("Mode", mode, MODES[mode][0])

        closeness = read_closeness()
        if time_in_mode < MODE_NUMBER_MS:
            show_mode_number(mode)
        else:
            name, draw_mode = MODES[mode]
            draw_mode(closeness, now)
        strip.write()


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    tof.stop()
    strip.fill(OFF)
    strip.write()
