# Lesson 12: drive around without bumping into things.
# Press button GP20 to start. Press it again to stop.
NAME = "12-collision-avoidance.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

from machine import Pin, PWM
from neopixel import NeoPixel
import time
import config
from robot import Motors, wait_for_button

TOO_CLOSE_MM = 200     # turn away from anything nearer than 20 cm

motors = Motors()
sensor = config.init_distance()
oled = config.init_display()
pixels = NeoPixel(Pin(config.NEOPIXEL_PIN), config.NUMBER_NEOPIXELS)
button = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)
speaker = PWM(Pin(config.SPEAKER_PIN))


def show(message, color, distance_mm):
    pixels.fill(color)
    pixels.write()
    oled.fill(0)
    oled.text(message, 0, 16)
    if distance_mm <= config.TOF_MAX_MM:
        oled.text("{:.0f} cm".format(distance_mm / 10), 0, 36)
    oled.show()


try:
    show("Press GP20", (0, 0, 30), 9999)
    wait_for_button()
    while button.value() == 1:
        distance = max(0, sensor.read() - config.TOF_ZERO_MM)
        if distance < TOO_CLOSE_MM:
            show("Turning", (40, 0, 0), distance)
            speaker.freq(440)
            speaker.duty_u16(20000)
            motors.turn_right()
            time.sleep(0.4)
            speaker.duty_u16(0)
        else:
            show("Forward", (0, 40, 0), distance)
            motors.forward()
        time.sleep_ms(20)
finally:
    motors.stop()           # always stop, even after an error
    speaker.duty_u16(0)
    sensor.stop()
    show("Stopped", (0, 0, 0), 9999)
