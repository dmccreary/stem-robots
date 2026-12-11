# Collision avoidance with a time-of-flight distance sensor
#
# A simpler version of main.py. There is no standby screen: the robot starts
# driving as soon as you run this program, so hold it or put it on the floor
# first. Whenever something is closer than TURN_DISTANCE, it backs up and
# turns in a random direction.
#
# The NeoPixels and speaker show what the robot is doing, the same way as in
# main.py: green = forward, purple = backing up, red + beep = turning right,
# blue + higher beep = turning left, yellow = stopped. The free blue GPIO
# LEDs show a distance bar: the more of them are lit, the more room there
# is ahead.

from machine import Pin, PWM, I2C
from utime import sleep
import random
import sys
import VL53L0X
from neopixel import NeoPixel   # built into MicroPython
import config

# key parameters (all distances are in centimeters)
POWER_LEVEL = 30000     # motor power: about 20000 up to config.MAX_POWER_LEVEL
TURN_DISTANCE = 12      # back up and turn when something is closer than this
REVERSE_TIME = 0.4      # seconds to back up
TURN_TIME = 0.4         # seconds to keep turning after the turn beep
SPEAKER_VOLUME = 1000   # speaker PWM duty: higher is louder
NEOPIXEL_BRIGHTNESS = 100   # 1 to 255

# get_distance() returns one of these when it can't give a distance
NO_SIGNAL = 999     # nothing is in range, so the path is clear
SENSOR_ERROR = -1   # the sensor did not answer

# NeoPixel colors (red, green, blue)
OFF = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 150, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
PURPLE = (75, 0, 130)

# ---------------------------------------------------------------------------
# Hardware setup -- every pin number comes from config.py
# ---------------------------------------------------------------------------
right_forward = PWM(Pin(config.RIGHT_FORWARD_PIN))
right_reverse = PWM(Pin(config.RIGHT_REVERSE_PIN))
left_forward = PWM(Pin(config.LEFT_FORWARD_PIN))
left_reverse = PWM(Pin(config.LEFT_REVERSE_PIN))
for motor in (right_forward, right_reverse, left_forward, left_reverse):
    motor.freq(config.MOTOR_PWM_FREQUENCY)
    motor.duty_u16(0)

buzzer = PWM(Pin(config.SPEAKER_PIN))
buzzer.duty_u16(0)

# the built-in driver sends the colors in the GRB order these LEDs expect,
# so we always give it (red, green, blue)
strip = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)

blue_leds = [Pin(pin, Pin.OUT) for pin in config.BLUE_LED_PINS]

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)

# ---------------------------------------------------------------------------
# Motors
# ---------------------------------------------------------------------------
def set_motors(right_fwd, right_rev, left_fwd, left_rev):
    right_forward.duty_u16(right_fwd)
    right_reverse.duty_u16(right_rev)
    left_forward.duty_u16(left_fwd)
    left_reverse.duty_u16(left_rev)

def stop():
    set_motors(0, 0, 0, 0)

def forward():
    set_motors(POWER_LEVEL, 0, POWER_LEVEL, 0)
    set_color(GREEN)

def reverse():
    set_motors(0, POWER_LEVEL, 0, POWER_LEVEL)
    set_color(PURPLE)

def turn_right():
    set_motors(POWER_LEVEL, 0, 0, POWER_LEVEL)
    set_color(RED)
    play_note(500, 0.1)

def turn_left():
    set_motors(0, POWER_LEVEL, POWER_LEVEL, 0)
    set_color(BLUE)
    play_note(700, 0.1)

def back_up_and_turn():
    reverse()
    sleep(REVERSE_TIME)
    if random.random() > 0.5:
        print('turning right')
        turn_right()
    else:
        print('turning left')
        turn_left()
    sleep(TURN_TIME)
    forward()

# ---------------------------------------------------------------------------
# Speaker and lights
# ---------------------------------------------------------------------------
def play_note(frequency, seconds):
    buzzer.freq(frequency)
    buzzer.duty_u16(SPEAKER_VOLUME)
    sleep(seconds)
    buzzer.duty_u16(0)

def play_error():
    play_note(150, 0.3)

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

def startup_lights():
    # sweep a light up the blue LEDs and back while the NeoPixels change
    # color, then play a rising "ready" chime
    colors = (RED, YELLOW, GREEN, BLUE, PURPLE)
    last = len(blue_leds) - 1
    sweep = list(range(last + 1)) + list(range(last - 1, -1, -1))
    for i in sweep:
        blue_leds[i].on()
        set_color(colors[i % len(colors)])
        sleep(0.08)
        blue_leds[i].off()
    set_color(OFF)
    for frequency in (523, 659, 784):   # C, E, G going up
        play_note(frequency, 0.08)

# ---------------------------------------------------------------------------
# Distance sensor
# ---------------------------------------------------------------------------
# time-of-flight calibration (the sensor reads in millimeters)
zero_dist = config.TOF_ZERO_DISTANCE   # the reading when something touches the sensor
max_dist = config.TOF_MAX_DISTANCE     # readings above this mean nothing is in range
# the farthest distance we can measure, about 28 cm
FAR_DISTANCE = (max_dist - zero_dist) // 10

def get_distance():
    # Return the distance to the nearest object in centimeters,
    # NO_SIGNAL if nothing is in range, or SENSOR_ERROR if the sensor
    # did not answer.
    global zero_dist
    try:
        tof_distance = tof.read()
    except (OSError, RuntimeError):   # an I2C error, or the driver's TimeoutError
        return SENSOR_ERROR
    if tof_distance > max_dist:
        return NO_SIGNAL
    # the closest reading we have ever seen becomes our zero point
    if tof_distance < zero_dist:
        zero_dist = tof_distance
    return (tof_distance - zero_dist) // 10   # millimeters to centimeters

def show_distance_bar(distance):
    # Light one blue LED for each step of free space between TURN_DISTANCE
    # and FAR_DISTANCE. Nothing in range (NO_SIGNAL) lights them all.
    step = (FAR_DISTANCE - TURN_DISTANCE) / len(blue_leds)
    for i in range(len(blue_leds)):
        blue_leds[i].value(distance > TURN_DISTANCE + i * step)

# ---------------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------------
def main():
    while True:
        distance = get_distance()
        show_distance_bar(distance)
        if distance == SENSOR_ERROR:
            print('the distance sensor did not answer')
            stop()
            set_color(RED)
            play_error()
            sleep(0.5)
        elif distance < TURN_DISTANCE:
            print('something at', distance, 'cm')
            back_up_and_turn()
        else:
            forward()

print('Collision avoidance with a time-of-flight sensor')
try:
    tof = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
    tof.start()   # measure all the time, so each read() is quick
except (OSError, RuntimeError):
    print('No distance sensor found on I2C bus', config.I2C_BUS, '- check its cable')
    set_color(RED)
    play_error()
    sys.exit()

startup_lights()

# This allows us to stop the robot with Stop or Control-C (a KeyboardInterrupt)
try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    print('stopping the motors and the sensor')
    stop()
    buzzer.duty_u16(0)
    set_color(YELLOW)   # yellow means stopped
    for led in blue_leds:
        led.off()
    tof.stop()
