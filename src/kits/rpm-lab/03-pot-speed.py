# 03-pot-speed.py
#
# One new idea: map the pot's ADC reading (0-65535) onto the motor's PWM
# duty cycle (0-MAX_POWER_LEVEL). Turn the dial and the motor speeds up and
# slows down. The script prints the power percentage so you can see the
# number behind the sound of the motor.

from machine import Pin, PWM, ADC
import time
import config

forward = PWM(Pin(config.MOTOR_FORWARD_PIN), freq=config.MOTOR_PWM_FREQUENCY)
reverse = PWM(Pin(config.MOTOR_REVERSE_PIN), freq=config.MOTOR_PWM_FREQUENCY)
pot = ADC(Pin(config.POT_PIN))


def pot_to_duty(reading):
    # The bottom of the dial means "off", even though a real pot rarely reads 0.
    if reading < config.POT_DEAD_ZONE:
        return 0
    return reading * config.MAX_POWER_LEVEL // 65535


def main():
    reverse.duty_u16(0)
    try:
        while True:
            duty = pot_to_duty(pot.read_u16())
            forward.duty_u16(duty)
            print("power %:", duty * 100 // config.MAX_POWER_LEVEL)
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        forward.duty_u16(0)
        reverse.duty_u16(0)
        print("stopped")


if __name__ == "__main__":
    main()
