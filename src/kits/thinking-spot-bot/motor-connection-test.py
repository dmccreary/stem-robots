# Test that each motor is plugged in the right way round.
#
# Spins one wheel at a time for 3 seconds, first forward and then in
# reverse, and prints which wheel should be moving. Each step starts with
# a beep, and the NeoPixels turn green for forward and red for reverse.
# Hold the robot up so its wheels can spin freely.
#
# If a wheel turns the wrong way, swap that motor's FORWARD and REVERSE pin
# numbers in config.py.

from machine import Pin, PWM
from utime import sleep
from neopixel import NeoPixel   # built into MicroPython
import config

POWER_LEVEL = config.MAX_POWER_LEVEL
NEOPIXEL_BRIGHTNESS = 100   # 1 to 255

right_forward = PWM(Pin(config.RIGHT_FORWARD_PIN))
right_reverse = PWM(Pin(config.RIGHT_REVERSE_PIN))
left_forward = PWM(Pin(config.LEFT_FORWARD_PIN))
left_reverse = PWM(Pin(config.LEFT_REVERSE_PIN))
motors = (right_forward, right_reverse, left_forward, left_reverse)
for motor in motors:
    motor.freq(config.MOTOR_PWM_FREQUENCY)
    motor.duty_u16(0)

buzzer = PWM(Pin(config.SPEAKER_PIN))
buzzer.duty_u16(0)

# the built-in driver sends the colors in the GRB order these LEDs expect,
# so we always give it (red, green, blue)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)

GREEN = (0, 255, 0)
RED = (255, 0, 0)
OFF = (0, 0, 0)

# (what to print, which motor pin, NeoPixel color)
STEPS = (
    ('right wheel forward', right_forward, GREEN),
    ('right wheel reverse', right_reverse, RED),
    ('left wheel forward', left_forward, GREEN),
    ('left wheel reverse', left_reverse, RED),
)

def set_color(color):
    # Show one color on every NeoPixel. The built-in driver has no
    # brightness setting, so we dim each part of the color ourselves.
    red, green, blue = color
    dimmed = (red * NEOPIXEL_BRIGHTNESS // 255,
              green * NEOPIXEL_BRIGHTNESS // 255,
              blue * NEOPIXEL_BRIGHTNESS // 255)
    for i in range(config.NUMBER_NEOPIXELS):
        strip[i] = dimmed
    strip.write()   # nothing changes on the LEDs until we call write()

def beep():
    buzzer.freq(600)
    buzzer.duty_u16(1000)
    sleep(0.1)
    buzzer.duty_u16(0)

def spin_wheel(name, motor, color):
    print(name)
    set_color(color)
    beep()
    motor.duty_u16(POWER_LEVEL)
    sleep(3)
    motor.duty_u16(0)
    set_color(OFF)
    sleep(2)

def stop():
    for motor in motors:
        motor.duty_u16(0)

def main():
    while True:
        for name, motor, color in STEPS:
            spin_wheel(name, motor, color)

# This allows us to stop the motors with Stop or Control-C (a KeyboardInterrupt)
try:
    main()
except KeyboardInterrupt:
    print('Got Control-c')
finally:
    print('shutting motors down')
    stop()
    buzzer.duty_u16(0)
    set_color(OFF)
