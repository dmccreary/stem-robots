# Lesson 4: beep and count each time button GP20 is pressed.
NAME = "04-button-and-sound.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

from machine import Pin, PWM
import time
import config

button = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)  # reads 0 when pressed
speaker = PWM(Pin(config.SPEAKER_PIN))
oled = config.init_display()


def beep(pitch, seconds):
    speaker.freq(pitch)         # how high the sound is
    speaker.duty_u16(20000)     # sound on
    time.sleep(seconds)
    speaker.duty_u16(0)         # sound off


def show(count):
    oled.fill(0)
    oled.text("Press GP20", 24, 16)
    oled.text("Count: " + str(count), 28, 36)
    oled.show()


count = 0
show(count)
try:
    while True:
        if button.value() == 0:
            count += 1
            show(count)
            beep(880, 0.1)
            while button.value() == 0:   # wait until you let go
                time.sleep_ms(10)
        time.sleep_ms(20)
finally:
    speaker.duty_u16(0)
