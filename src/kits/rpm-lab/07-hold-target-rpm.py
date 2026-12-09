# 07-hold-target-rpm.py
#
# The combined program: pot + motor + interrupts + RPM, closed into a
# feedback loop. The pot now sets a TARGET speed (0 to MAX_TARGET_RPM)
# instead of a power level. Every control step we measure the real RPM,
# find the error (target - actual), and nudge the power up or down by an
# amount proportional to that error. Gently pinch the wheel to add load:
# with 05-measure-rpm.py the wheel slows down, but here the program adds
# power to hold the speed. Watch it in Thonny's Plotter.
#
# Tune CONTROL_GAIN in config.py: too small and the motor is slow to reach
# the target; too big and the speed overshoots and wobbles.

from machine import Pin, PWM, ADC
import machine
import time
import config

motor = PWM(Pin(config.MOTOR_PIN), freq=config.MOTOR_PWM_FREQUENCY)
pot = ADC(Pin(config.POT_PIN))
sensor = Pin(config.SPEED_SENSOR_PIN, Pin.IN)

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


def main():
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
                duty = 0                       # dial at the bottom = stop
            else:
                error = target - actual        # positive = too slow
                duty = clamp(int(duty + config.CONTROL_GAIN * error),
                             0, config.MAX_POWER_LEVEL)
            motor.duty_u16(duty)

            print("target:", target, "rpm:", round(actual),
                  "power:", duty * 100 // config.MAX_POWER_LEVEL)
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)
        motor.duty_u16(0)
        print("stopped")


if __name__ == "__main__":
    main()
