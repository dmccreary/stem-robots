# 11-table-display.py
#
# A calm table display, for when the kit sits on a table all day with the
# sensor facing up and volunteers sitting next to it.
#
# The kit's main.py runs the hands-free demo at power-up. To start this
# calmer display at power-up instead, copy it onto the Pico as main.py:
#     mpremote cp 11-table-display.py :main.py
#
#   WAITING  Nobody is near. A soft rainbow slowly breathes at low
#            brightness, and every 20 seconds one dot sweeps toward
#            pixel 0 as a "wave here" hint. It's calm enough to sit next
#            to all day.
#   PLAYING  A hand comes within 50 cm of the sensor. The strip jumps
#            straight into one of the eight modes from 09-mode.py. Each
#            new visitor gets the next mode, and the buttons change modes
#            too.
#   After 10 seconds with no hand, the strip fades out and goes back to
#   WAITING.
#
# For volunteers: hold either button for 2 seconds to turn QUIET mode on
# or off. In quiet mode the waiting animation stops and only one dim pixel
# glows, but the strip still plays when a hand comes by. Quiet mode turns
# off again whenever the Pico restarts.
#
# One steady red pixel at power-up means the Pico couldn't find the
# distance sensor. Plug the Pico into a computer and run 02-probe.py.

from machine import Pin, I2C
from neopixel import NeoPixel
from time import ticks_ms, ticks_diff, ticks_add, sleep, sleep_ms
from math import sqrt, cos, pi
import random
import json
import VL53L0X
import config

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_PIXELS)
next_button = Pin(config.NEXT_BUTTON_PIN, Pin.IN, Pin.PULL_UP)
previous_button = Pin(config.PREVIOUS_BUTTON_PIN, Pin.IN, Pin.PULL_UP)

try:
    tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
except OSError:
    tof = None   # no sensor answered; main() shows a red pixel

NUMBER_PIXELS = config.NUMBER_PIXELS
MAX_DISTANCE = config.TOF_MAX_DISTANCE
BRIGHTNESS = 0.5          # brightness while PLAYING (1.0 is full power)
MODE_NUMBER_MS = 800      # how long the white mode-number pixel shows

# --- Waiting animation ----------------------------------------------------
BREATH_MS = 6000          # one slow breath in and out takes 6 seconds
BREATH_LOW = 0.02         # the dimmest point of a breath (2% power)
BREATH_HIGH = 0.10        # the brightest point of a breath (10% power)
COLOR_DRIFT_MS = 60000    # the rainbow's colors drift all the way round once a minute
SWEEP_EVERY_MS = 20000    # a "wave here" sweep every 20 seconds
SWEEP_STEP_MS = 150       # the sweep's dot moves one pixel every 150 ms
SWEEP_LEVEL = 0.15        # the sweep's dot glows at 15% power
FADE_STEPS = 20           # going back to WAITING fades out over 20 x 50 ms = 1 s

# --- When to wake up and go back to sleep ---------------------------------
WAKE_READINGS = 2         # a hand must show up in 2 readings in a row
IDLE_SECONDS = 10         # no hand for this long means the visitor has left

# --- Buttons --------------------------------------------------------------
LONG_PRESS_MS = 2000      # hold a button this long to switch quiet mode

QUIET_PIXEL = 0           # the one pixel that glows in quiet mode
QUIET_COLOR = (0, 0, 6)   # a very dim blue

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
    # Returns None when nothing is in range. Otherwise returns 0.0 (far
    # away) up to 1.0 (touching), on the same square-root scale as
    # 08-display-dist-test.py and 09-mode.py.
    raw = tof.read()
    distance = raw - zero_distance
    # a raw 0 is a glitch and 8190 means nothing is there: neither is real
    if raw == 0 or raw >= config.TOF_NO_TARGET or distance > MAX_DISTANCE:
        return None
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


# ---------------------------------------------------------------------------
# What the strip shows while it waits for a visitor
# ---------------------------------------------------------------------------

def scale(color, level):
    # Scale a color to a fraction of full power (level 0.0 to 1.0)
    return (int(color[0] * level), int(color[1] * level), int(color[2] * level))


def draw_waiting(waiting_ms):
    # A dim rainbow that slowly breathes. waiting_ms counts from the moment
    # WAITING started, so every breath starts from dark after a fade-out.
    breath = 0.5 - 0.5 * cos(2 * pi * (waiting_ms % BREATH_MS) / BREATH_MS)  # 0 -> 1 -> 0
    level = BREATH_LOW + (BREATH_HIGH - BREATH_LOW) * breath
    drift = waiting_ms * 256 // COLOR_DRIFT_MS
    for i in range(NUMBER_PIXELS):
        strip[i] = scale(color_wheel(i * 256 // NUMBER_PIXELS + drift), level)

    # The "wave here" hint: every SWEEP_EVERY_MS, one dot runs from the
    # far end (pixel 7) to the touching end (pixel 0) with a short tail.
    step = (waiting_ms % SWEEP_EVERY_MS) // SWEEP_STEP_MS
    if waiting_ms >= SWEEP_EVERY_MS and step < NUMBER_PIXELS:
        pixel = NUMBER_PIXELS - 1 - step
        strip[pixel] = scale(WHITE, SWEEP_LEVEL)
        if pixel + 1 < NUMBER_PIXELS:
            strip[pixel + 1] = scale(WHITE, SWEEP_LEVEL / 4)


def draw_quiet():
    # Quiet mode: one dim pixel shows the display is on and listening
    strip.fill(OFF)
    strip[QUIET_PIXEL] = QUIET_COLOR


def fade_out():
    # Dim whatever is on the strip a little at a time, about one second in all
    for _ in range(FADE_STEPS):
        for i in range(NUMBER_PIXELS):
            r, g, b = strip[i]
            strip[i] = (r * 3 // 4, g * 3 // 4, b * 3 // 4)
        strip.write()
        sleep_ms(50)


# ---------------------------------------------------------------------------
# Buttons: a short press changes the mode, a long press switches quiet mode
# ---------------------------------------------------------------------------

buttons = [next_button, previous_button]
button_names = ["next", "previous"]
last_raw = [1, 1]          # each button's reading last time round the loop
steady = [1, 1]            # each button's debounced value: 1 up, 0 down
pressed_at = [0, 0]        # when each button went down
long_press_done = [False, False]


def check_buttons(now):
    # Returns "next", "previous", "long" or None.
    # A short press counts when the button comes back UP, because until
    # then we can't tell whether it's going to be a long press.
    event = None
    for i in range(len(buttons)):
        raw = buttons[i].value()
        # Debounce: only believe a change when two readings in a row agree
        if raw == last_raw[i] and raw != steady[i]:
            steady[i] = raw
            if raw == 0:                       # it just went down
                pressed_at[i] = now
                long_press_done[i] = False
            elif not long_press_done[i]:       # it just came up after a short press
                event = button_names[i]
        last_raw[i] = raw
        # Held down long enough? That's a long press (counted only once)
        if steady[i] == 0 and not long_press_done[i]:
            if ticks_diff(now, pressed_at[i]) >= LONG_PRESS_MS:
                long_press_done[i] = True
                event = "long"
    return event


# ---------------------------------------------------------------------------
# The main loop
# ---------------------------------------------------------------------------

WAITING = "waiting"
PLAYING = "playing"


def show_sensor_error():
    # One steady red pixel tells a volunteer the sensor wasn't found
    print("No distance sensor found. Run 02-probe.py to check the wiring.")
    strip.fill(OFF)
    strip[0] = (32, 0, 0)
    strip.write()
    while True:
        sleep(1)


def main():
    if tof is None:
        show_sensor_error()

    tof.start()
    state = WAITING
    quiet = False
    mode = len(MODES) - 1     # so the first visitor gets mode 0
    hand_readings = 0         # how many readings in a row have seen a hand
    now = ticks_ms()
    last_hand = now           # the last time anyone was here
    waiting_since = now
    mode_number_until = now
    print("Waiting for a visitor")

    while True:
        now = ticks_ms()
        event = check_buttons(now)
        closeness = read_closeness()
        if closeness is None:
            hand_readings = 0
        else:
            hand_readings += 1
            last_hand = now

        # --- buttons ---
        if event == "long":
            quiet = not quiet
            print("Quiet mode", "on" if quiet else "off")
        elif event == "next" or event == "previous":
            change = 1 if event == "next" else -1
            mode = (mode + change) % len(MODES)
            mode_number_until = ticks_add(now, MODE_NUMBER_MS)
            last_hand = now      # pressing a button counts as a visitor too
            state = PLAYING
            print("Mode", mode, MODES[mode][0])

        # --- wake up, or go back to waiting ---
        if state == WAITING and hand_readings >= WAKE_READINGS:
            state = PLAYING
            mode = (mode + 1) % len(MODES)   # each new visitor gets the next mode
            print("Visitor! Mode", mode, MODES[mode][0])
        elif state == PLAYING and ticks_diff(now, last_hand) > IDLE_SECONDS * 1000:
            fade_out()
            state = WAITING
            waiting_since = ticks_ms()
            print("Waiting for a visitor")
            continue

        # --- draw ---
        if state == PLAYING:
            if ticks_diff(mode_number_until, now) > 0:
                show_mode_number(mode)
            else:
                name, draw_mode = MODES[mode]
                draw_mode(0.0 if closeness is None else closeness, now)
        elif quiet:
            draw_quiet()
        else:
            draw_waiting(ticks_diff(now, waiting_since))
        strip.write()


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    if tof is not None:
        tof.stop()
    strip.fill(OFF)
    strip.write()
