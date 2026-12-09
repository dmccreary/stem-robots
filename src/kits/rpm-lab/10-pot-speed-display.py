# 10-pot-speed-display.py
#
# One new idea: put the open-loop lab from 05-measure-rpm.py on the round
# display. The pot sets the motor POWER directly (no feedback loop), and
# the screen shows:
#   - a yellow arc around the edge that grows with the power setting
#   - the measured RPM in big digits in the middle
#   - the power percent in small text underneath
# Turn the dial slowly and watch how RPM follows power. Pinch the wheel:
# unlike 09-rpm-gauge.py, the power stays the same, so the RPM just drops.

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

# Half a second per reading: steadier than 250 ms, faster than 1 second.
# Each pulse is worth 60000 / 500 / 20 = 6 RPM.
UPDATE_MS = 500

# ---------------------------------------------------------------------------
# Speed measurement (same as lessons 04-09)
# ---------------------------------------------------------------------------
pulse_count = 0
last_pulse_us = time.ticks_us()   # start from "now", not 0 (see on_pulse)


def on_pulse(pin):
    global pulse_count, last_pulse_us
    now = time.ticks_us()
    if time.ticks_diff(now, last_pulse_us) > config.DEBOUNCE_US:
        pulse_count += 1
    last_pulse_us = now   # always remember this edge (see 04-count-pulses.py)


def take_pulses():
    global pulse_count
    state = machine.disable_irq()
    count = pulse_count
    pulse_count = 0
    machine.enable_irq(state)
    return count


def pot_to_duty(reading):
    # Same as 05-measure-rpm.py: never more than MAX_POWER_LEVEL.
    if reading < config.POT_DEAD_ZONE:
        return 0
    return reading * config.MAX_POWER_LEVEL // 65535


# ---------------------------------------------------------------------------
# Power arc (same idea as 09-rpm-gauge.py, but it shows power, not RPM)
# ---------------------------------------------------------------------------
CENTER = config.DISPLAY_WIDTH // 2
RADIUS_OUTER = 116
RADIUS_INNER = 104
STEP_DEGREES = 2
TOTAL_STEPS = 360 // STEP_DEGREES

SEGMENTS = []
for step in range(TOTAL_STEPS):
    angle = math.radians(step * STEP_DEGREES - 90)   # step 0 = 12 o'clock
    x0 = CENTER + int(RADIUS_INNER * math.cos(angle))
    y0 = CENTER + int(RADIUS_INNER * math.sin(angle))
    x1 = CENTER + int(RADIUS_OUTER * math.cos(angle))
    y1 = CENTER + int(RADIUS_OUTER * math.sin(angle))
    SEGMENTS.append((min(x0, x1), min(y0, y1), abs(x1 - x0) + 1, abs(y1 - y0) + 1))

lit_steps = 0


def draw_arc(percent):
    # Only repaint the segments that changed since last time.
    global lit_steps
    target_steps = percent * TOTAL_STEPS // 100
    if target_steps > lit_steps:
        for x, y, w, h in SEGMENTS[lit_steps:target_steps]:
            display.fill_rect(x, y, w, h, config.YELLOW)
    elif target_steps < lit_steps:
        for x, y, w, h in SEGMENTS[target_steps:lit_steps]:
            display.fill_rect(x, y, w, h, config.DARK_GRAY)
    lit_steps = target_steps


def draw_numbers(rpm, percent):
    # Fixed-width text with a black background erases the old digits.
    display.text(BIG_FONT, "%4d" % rpm, CENTER - 32, CENTER - 30,
                 config.WHITE, config.BLACK)
    display.text(FONT, "RPM", CENTER - 12, CENTER + 6, config.WHITE, config.BLACK)
    display.text(FONT, "power %3d%%" % percent, CENTER - 40, CENTER + 32,
                 config.YELLOW, config.BLACK)


def setup_screen():
    display.fill(config.BLACK)
    for x, y, w, h in SEGMENTS:          # gray track for the arc to fill
        display.fill_rect(x, y, w, h, config.DARK_GRAY)


def main():
    setup_screen()
    sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
    take_pulses()   # start the first reading from zero
    try:
        while True:
            duty = pot_to_duty(pot.read_u16())
            motor.duty_u16(duty)
            # "percent" is percent of MAX_POWER_LEVEL, the kit's top setting.
            percent = duty * 100 // config.MAX_POWER_LEVEL

            time.sleep_ms(UPDATE_MS)
            revolutions = take_pulses() / config.PULSES_PER_REVOLUTION
            rpm = revolutions * 60000 / UPDATE_MS

            draw_arc(percent)
            draw_numbers(round(rpm), percent)
            print("power:", percent, "rpm:", round(rpm))
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)
        motor.duty_u16(0)
        display.fill(config.BLACK)
        print("stopped")


if __name__ == "__main__":
    main()
