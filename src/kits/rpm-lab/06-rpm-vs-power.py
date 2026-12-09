# 06-rpm-vs-power.py
#
# One new idea: run an experiment and collect data automatically. The script
# steps the motor power from 0% to 100% in 10% steps. At each step it waits
# for the motor to settle, measures the RPM, and prints one "power,rpm" row.
# Copy the rows into a spreadsheet and graph them. Look for two things:
#   1. the lowest power that actually turns the wheel (the "stall" point)
#   2. whether RPM goes up in a straight line or curves off at the top
# The pot is not used here -- the program sets the power for you.

from machine import Pin, PWM
import machine
import time
import config

motor = PWM(Pin(config.MOTOR_PIN), freq=config.MOTOR_PWM_FREQUENCY)
sensor = Pin(config.SPEED_SENSOR_PIN, Pin.IN)

SETTLE_MS = 1500   # give the motor time to reach its new speed
STEP_PERCENT = 10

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


def measure_rpm():
    take_pulses()                         # throw away pulses from settling
    time.sleep_ms(config.SAMPLE_PERIOD_MS)
    revolutions = take_pulses() / config.PULSES_PER_REVOLUTION
    return revolutions * 60000 / config.SAMPLE_PERIOD_MS


def main():
    sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
    print("power,rpm")
    try:
        for percent in range(0, 101, STEP_PERCENT):
            motor.duty_u16(config.MAX_POWER_LEVEL * percent // 100)
            time.sleep_ms(SETTLE_MS)
            print("%d,%d" % (percent, round(measure_rpm())))
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)
        motor.duty_u16(0)
        print("done")


if __name__ == "__main__":
    main()
