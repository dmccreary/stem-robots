# 01-probe.py
#
# Diagnostic first: check the wiring of every part BEFORE the motor ever
# spins. Turn the wheel slowly by hand and twist the pot. This script prints
# the sensor's 0/1 state each time it changes (and blinks the onboard LED),
# plus the pot reading every half second, so you can see each part respond.

from machine import Pin, ADC
import time
import config

sensor = Pin(config.SPEED_SENSOR_PIN, Pin.IN)
pot = ADC(Pin(config.POT_PIN))
led = Pin(config.LED_PIN, Pin.OUT)

# Make sure the motor is OFF while we probe -- both L293D inputs LOW.
Pin(config.MOTOR_FORWARD_PIN, Pin.OUT, value=0)
Pin(config.MOTOR_REVERSE_PIN, Pin.OUT, value=0)


def main():
    print("RPM Lab probe")
    print("  speed sensor on GP%d, pot on GP%d" % (config.SPEED_SENSOR_PIN, config.POT_PIN))
    print("Turn the wheel slowly by hand, then twist the pot. Ctrl+C to stop.")
    last_state = sensor.value()
    changes = 0
    last_print = time.ticks_ms()
    try:
        while True:
            state = sensor.value()
            if state != last_state:          # the sensor flipped 0 <-> 1
                changes += 1
                led.value(state)             # LED follows the sensor
                print("sensor =", state, " changes =", changes)
                last_state = state
            if time.ticks_diff(time.ticks_ms(), last_print) >= 500:
                print("pot =", pot.read_u16())
                last_print = time.ticks_ms()
            time.sleep_ms(1)
    except KeyboardInterrupt:
        pass
    finally:
        led.value(0)
        # One full turn by hand should show about 2 x PULSES_PER_REVOLUTION changes
        # (each pulse is one 0->1 change and one 1->0 change).
        print("Total sensor changes:", changes)


if __name__ == "__main__":
    main()
