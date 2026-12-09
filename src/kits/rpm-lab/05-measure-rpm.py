# 05-measure-rpm.py
#
# One new idea: turn a pulse count into a speed. We count pulses for one
# sample period, then
#     RPM = pulses / PULSES_PER_REVOLUTION * (60000 / SAMPLE_PERIOD_MS)
# The pot still sets the motor power (from 03-pot-speed.py), so turn the
# dial and watch the RPM follow. Open Thonny's Plotter (View > Plotter) to
# graph power and RPM together.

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
    # Read the count and reset it to 0 with interrupts paused, so a pulse
    # can't sneak in between the two steps and get lost.
    global pulse_count
    state = machine.disable_irq()
    count = pulse_count
    pulse_count = 0
    machine.enable_irq(state)
    return count


def pulses_to_rpm(pulses):
    revolutions = pulses / config.PULSES_PER_REVOLUTION
    return revolutions * 60000 / config.SAMPLE_PERIOD_MS


def pot_to_duty(reading):
    if reading < config.POT_DEAD_ZONE:
        return 0
    return reading * config.MAX_POWER_LEVEL // 65535


def main():
    sensor.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)
    take_pulses()   # start the first sample from zero
    try:
        while True:
            duty = pot_to_duty(pot.read_u16())
            motor.duty_u16(duty)
            time.sleep_ms(config.SAMPLE_PERIOD_MS)
            rpm = pulses_to_rpm(take_pulses())
            print("power:", duty * 100 // config.MAX_POWER_LEVEL, "rpm:", round(rpm))
    except KeyboardInterrupt:
        pass
    finally:
        sensor.irq(handler=None)
        motor.duty_u16(0)
        print("stopped")


if __name__ == "__main__":
    main()
