# 02-motor-test.py
#
# One new idea: drive the motor through the L293D. The motor runs forward at
# half power for 2 seconds, stops, runs in reverse for 2 seconds, and stops.
# If it only spins one way (or not at all), check IN1/IN2, EN1, and the
# L293D's two power pins before going on.

from machine import Pin, PWM
import time
import config

forward = PWM(Pin(config.MOTOR_FORWARD_PIN), freq=config.MOTOR_PWM_FREQUENCY)
reverse = PWM(Pin(config.MOTOR_REVERSE_PIN), freq=config.MOTOR_PWM_FREQUENCY)

HALF_POWER = config.MAX_POWER_LEVEL // 2


def stop():
    forward.duty_u16(0)
    reverse.duty_u16(0)


def main():
    try:
        print("forward")
        reverse.duty_u16(0)          # never drive both inputs at once
        forward.duty_u16(HALF_POWER)
        time.sleep(2)

        print("stop")
        stop()
        time.sleep(1)

        print("reverse")
        forward.duty_u16(0)
        reverse.duty_u16(HALF_POWER)
        time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        stop()
        print("stopped")


if __name__ == "__main__":
    main()
