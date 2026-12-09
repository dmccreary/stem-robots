# 04-count-pulses.py
#
# One new idea: a GPIO interrupt. Instead of checking the sensor pin over and
# over (polling, like 01-probe.py), we ask the Pico to run a tiny function
# for us every time the pin goes from 0 to 1. Turn the wheel by hand: one
# full turn should add PULSES_PER_REVOLUTION to the count.

from machine import Pin
import time
import config

sensor = Pin(config.SPEED_SENSOR_PIN, Pin.IN)

pulse_count = 0
last_pulse_us = time.ticks_us()   # start from "now", not 0 (see on_pulse)


def on_pulse(pin):
    # Interrupt handler: keep it short -- no printing, no sleeping.
    global pulse_count, last_pulse_us
    now = time.ticks_us()
    if time.ticks_diff(now, last_pulse_us) > config.DEBOUNCE_US:  # skip chatter
        pulse_count += 1
    # Always remember this edge. ticks_us() wraps around about every 18
    # minutes, so a time saved long ago can make ticks_diff() go negative
    # and block counting; updating it on every edge keeps it fresh.
    last_pulse_us = now


def main():
    sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
    print("Turn the wheel by hand. One turn = %d pulses." % config.PULSES_PER_REVOLUTION)
    try:
        while True:
            turns = pulse_count / config.PULSES_PER_REVOLUTION
            print("pulses:", pulse_count, " turns: %.2f" % turns)
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)   # stop the interrupt
        print("final pulse count:", pulse_count)


if __name__ == "__main__":
    main()
