# 02-motor-test.py
#
# One new idea: drive the motor through the L293D. The motor runs at half
# power for 2 seconds, then full power for 2 seconds, then stops. If it
# doesn't turn at all, check GP16 -> L293D pin 15, that pin 10 is on GND,
# that pin 9 (EN) is on 5V, and the L293D's two power pins (8 and 16).

from machine import Pin, PWM
import time
import config

motor = PWM(Pin(config.MOTOR_PIN), freq=config.MOTOR_PWM_FREQUENCY)

HALF_POWER = config.MAX_POWER_LEVEL // 2


def main():
    try:
        print("half power")
        motor.duty_u16(HALF_POWER)   # on for half of every PWM cycle
        time.sleep(2)

        print("full power")
        motor.duty_u16(config.MAX_POWER_LEVEL)
        time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        motor.duty_u16(0)
        print("stopped")


if __name__ == "__main__":
    main()
