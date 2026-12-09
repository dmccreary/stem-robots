# 09-rpm-gauge.py
#
# The final program: everything from 07-hold-target-rpm.py, plus a live
# speedometer on the round display. The pot sets a target RPM, the feedback
# loop holds it, and the screen shows:
#   - a green arc around the edge that grows with the measured RPM
#   - the measured RPM in big digits in the middle
#   - the target RPM in small text underneath
# Pinch the wheel and watch the arc dip, then recover as power rises.

from machine import Pin, PWM, ADC
import machine
import math
import time
import config
import vga1_8x16 as FONT
import vga1_bold_16x32 as BIG_FONT

motor = PWM(Pin(config.MOTOR_PIN), freq=config.MOTOR_PWM_FREQUENCY)
pot = ADC(Pin(config.POT_PIN))
sensor = Pin(config.SPEED_SENSOR_PIN, Pin.IN)
display = config.init_display()

# ---------------------------------------------------------------------------
# Speed measurement (same as lessons 04-07)
# ---------------------------------------------------------------------------
pulse_count = 0
last_pulse_us = time.ticks_us()   # start from "now", not 0 (see on_pulse)


def on_pulse(pin):
    global pulse_count, last_pulse_us
    now = time.ticks_us()
    if time.ticks_diff(now, last_pulse_us) > config.DEBOUNCE_US:
        pulse_count += 1
    # Always remember this edge. ticks_us() wraps around about every 18
    # minutes, so a time saved long ago can make ticks_diff() go negative
    # and block counting; updating it on every edge keeps it fresh.
    last_pulse_us = now


def take_pulses():
    global pulse_count
    state = machine.disable_irq()
    count = pulse_count
    pulse_count = 0
    machine.enable_irq(state)
    return count


def pot_to_target_rpm(reading):
    if reading < config.POT_DEAD_ZONE:
        return 0
    return reading * config.MAX_TARGET_RPM // 65535


def clamp(value, low, high):
    return max(low, min(high, value))


# ---------------------------------------------------------------------------
# Gauge drawing
# ---------------------------------------------------------------------------
CENTER = config.DISPLAY_WIDTH // 2
RADIUS_OUTER = 116        # just inside the edge of the round glass
RADIUS_INNER = 104        # arc thickness = 12 px
STEP_DEGREES = 2
TOTAL_STEPS = 360 // STEP_DEGREES

# Work out each arc segment's rectangle once at startup, so the main loop
# never does trig. One fill_rect() per segment is far faster than drawing
# lines pixel by pixel on this driver.
SEGMENTS = []
for step in range(TOTAL_STEPS):
    angle = math.radians(step * STEP_DEGREES - 90)   # step 0 = 12 o'clock
    x0 = CENTER + int(RADIUS_INNER * math.cos(angle))
    y0 = CENTER + int(RADIUS_INNER * math.sin(angle))
    x1 = CENTER + int(RADIUS_OUTER * math.cos(angle))
    y1 = CENTER + int(RADIUS_OUTER * math.sin(angle))
    SEGMENTS.append((min(x0, x1), min(y0, y1), abs(x1 - x0) + 1, abs(y1 - y0) + 1))

lit_steps = 0   # how many segments are green right now


def draw_arc(rpm):
    # Only redraw the segments that changed since last time.
    global lit_steps
    full_scale = config.MAX_TARGET_RPM * 1.2          # leave room above target
    target_steps = int(clamp(rpm / full_scale, 0, 1) * TOTAL_STEPS)
    if target_steps > lit_steps:
        for x, y, w, h in SEGMENTS[lit_steps:target_steps]:
            display.fill_rect(x, y, w, h, config.GREEN)
    elif target_steps < lit_steps:
        for x, y, w, h in SEGMENTS[target_steps:lit_steps]:
            display.fill_rect(x, y, w, h, config.DARK_GRAY)
    lit_steps = target_steps


def draw_numbers(rpm, target):
    # Fixed-width text with a black background erases the old digits.
    display.text(BIG_FONT, "%4d" % rpm, CENTER - 32, CENTER - 30,
                 config.WHITE, config.BLACK)
    display.text(FONT, "RPM", CENTER - 12, CENTER + 6, config.WHITE, config.BLACK)
    display.text(FONT, "target %3d" % target, CENTER - 40, CENTER + 32,
                 config.YELLOW, config.BLACK)


def setup_screen():
    display.fill(config.BLACK)
    for x, y, w, h in SEGMENTS:          # gray track for the arc to fill
        display.fill_rect(x, y, w, h, config.DARK_GRAY)


# ---------------------------------------------------------------------------
# Main loop: measure, correct the power, update the gauge
# ---------------------------------------------------------------------------
def main():
    setup_screen()
    sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
    duty = 0
    take_pulses()
    try:
        while True:
            time.sleep_ms(config.CONTROL_PERIOD_MS)
            revolutions = take_pulses() / config.PULSES_PER_REVOLUTION
            actual = revolutions * 60000 / config.CONTROL_PERIOD_MS
            target = pot_to_target_rpm(pot.read_u16())

            if target == 0:
                duty = 0
            else:
                error = target - actual
                duty = clamp(int(duty + config.CONTROL_GAIN * error),
                             0, config.MAX_POWER_LEVEL)
            motor.duty_u16(duty)

            draw_arc(actual)
            draw_numbers(round(actual), target)
            print("target:", target, "rpm:", round(actual),
                  "power:", duty * 100 // config.MAX_POWER_LEVEL)
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)
        motor.duty_u16(0)
        display.fill(config.BLACK)
        print("stopped")


if __name__ == "__main__":
    main()
