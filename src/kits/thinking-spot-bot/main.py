# main.py -- runs automatically every time the Thinking Spot Robot powers up.
#
# Collision avoidance with a time-of-flight distance sensor.
#
# At power-up the robot plays a "ready" chime and waits in standby, showing
# the logo and the distance to the nearest object. Hold your hand closer than
# START_DISTANCE (10 cm) to the sensor and it starts driving right away.
# Whenever something is closer than TURN_DISTANCE, it backs up and turns in
# a random direction.
#
# The NeoPixels and the speaker show what the robot is doing:
#
#   What the robot is doing          NeoPixels      Speaker
#   -------------------------------  -------------  ------------------------
#   powering up, ready to go         (off)          rising "ready" chime
#   standby, waiting for a hand      slow rainbow   (quiet)
#   hand seen, starting to drive     green          quick "go" chirp
#   driving forward                  green          (quiet)
#   backing up                       purple         (quiet)
#   turning right                    red            short high beep
#   turning left                     blue           short higher beep
#   distance sensor not answering    red            low buzz, repeating
#   stopped (Stop or Ctrl+C)         yellow         (quiet)
#
# Press Stop (or Ctrl+C) in Thonny to stop the robot.

from machine import Pin, PWM, I2C
from utime import sleep
import random
import sys
import VL53L0X
from neopixel import NeoPixel   # built into MicroPython
import config
import logo

# key parameters (all distances are in centimeters)
POWER_LEVEL = 30000     # motor power: about 20000 up to config.MAX_POWER_LEVEL
START_DISTANCE = 10     # wave a hand closer than this to start driving
TURN_DISTANCE = 12      # back up and turn when something is closer than this
REVERSE_TIME = 0.4      # seconds to back up
TURN_TIME = 0.4         # seconds to keep turning after the turn beep
SPEAKER_VOLUME = 1000   # speaker PWM duty: higher is louder
NEOPIXEL_BRIGHTNESS = 100   # 1 to 255

# get_distance() returns one of these when it can't give a distance
NO_SIGNAL = 999     # nothing is in range, so the path is clear
SENSOR_ERROR = -1   # the sensor did not answer

# NeoPixel colors (red, green, blue)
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

i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)

oled = config.init_display()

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
# Speaker
# ---------------------------------------------------------------------------
def play_note(frequency, seconds):
    buzzer.freq(frequency)
    buzzer.duty_u16(SPEAKER_VOLUME)
    sleep(seconds)
    buzzer.duty_u16(0)

def play_ready():
    for frequency in (523, 659, 784):   # C, E, G going up
        play_note(frequency, 0.08)

def play_go():
    play_note(784, 0.05)
    play_note(1047, 0.05)

def play_error():
    play_note(150, 0.3)

# ---------------------------------------------------------------------------
# NeoPixels
# ---------------------------------------------------------------------------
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

def wheel(position):
    # Turn a number from 0 to 255 into a color.
    # The colors go red -> green -> blue -> back to red.
    if position < 85:
        return (255 - position * 3, position * 3, 0)
    if position < 170:
        position -= 85
        return (0, 255 - position * 3, position * 3)
    position -= 170
    return (position * 3, 0, 255 - position * 3)

rainbow_position = 0
def rainbow_step():
    # move both NeoPixels one step around the color wheel
    global rainbow_position
    set_color(wheel(rainbow_position))
    rainbow_position = (rainbow_position + 5) % 256

# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------
last_screen = None
def update_display(status, distance=None):
    # Draw the logo, what the robot is doing, and the distance.
    # The text column is 8 characters wide; the logo fills the right half.
    # Skip the redraw when nothing on the screen would change.
    global last_screen
    if (status, distance) == last_screen:
        return
    last_screen = (status, distance)
    oled.fill(0)
    logo.draw(oled)
    oled.text(status, 0, 44)
    if distance == NO_SIGNAL:
        oled.text("Too far", 0, 54)
    elif distance == SENSOR_ERROR:
        oled.text("error", 0, 54)
    elif distance is not None:
        oled.text(str(distance) + " cm", 0, 54)
    oled.show()

# ---------------------------------------------------------------------------
# Distance sensor
# ---------------------------------------------------------------------------
# time-of-flight calibration (the sensor reads in millimeters)
zero_dist = config.TOF_ZERO_DISTANCE   # the reading when something touches the sensor
max_dist = config.TOF_MAX_DISTANCE     # readings above this mean nothing is in range

def start_sensor():
    # Return the sensor, already measuring, or None if it doesn't answer.
    try:
        sensor = VL53L0X.VL53L0X(i2c, config.TIME_OF_FLIGHT_I2C_ADDRESS)
        sensor.start()   # measure all the time, so each read() is quick
        return sensor
    except (OSError, RuntimeError):
        return None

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

def show_sensor_error():
    stop()
    set_color(RED)
    update_display("Sensor", SENSOR_ERROR)
    play_error()

# ---------------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------------
def main():
    driving = False
    while True:
        distance = get_distance()
        if distance == SENSOR_ERROR:
            print('the distance sensor did not answer')
            show_sensor_error()
            sleep(0.5)
            continue
        if not driving:
            # wave your hand in front of the sensor to start driving
            if distance < START_DISTANCE:
                print('hand seen at', distance, 'cm - starting to drive')
                play_go()
                driving = True
            else:
                update_display("Standby", distance)
                rainbow_step()
        # not "else": a hand wave starts driving in this same pass
        if driving:
            update_display("Driving", distance)
            if distance < TURN_DISTANCE:
                back_up_and_turn()
            else:
                forward()

print('Thinking Spot Robot: collision avoidance with a time-of-flight sensor')
update_display("Starting")
tof = start_sensor()
if tof is None:
    print('No distance sensor found on I2C bus', config.I2C_BUS,
          '- check its cable, then press Reset')
    show_sensor_error()
    sys.exit()

print('Standby: wave a hand closer than', START_DISTANCE, 'cm to start driving')
play_ready()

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
    update_display("Stopped")
    tof.stop()
