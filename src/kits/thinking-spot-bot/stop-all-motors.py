# Stop both motors and silence the speaker.
#
# Run this if the robot keeps driving or beeping after a program crashes or
# is stopped at the wrong moment.

from machine import Pin, PWM
import config

for pin in (config.RIGHT_FORWARD_PIN, config.RIGHT_REVERSE_PIN,
            config.LEFT_FORWARD_PIN, config.LEFT_REVERSE_PIN,
            config.SPEAKER_PIN):
    PWM(Pin(pin)).duty_u16(0)

print('motors stopped and speaker off')
