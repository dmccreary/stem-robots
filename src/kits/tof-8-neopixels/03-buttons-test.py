# 03-buttons-test.py
#
# Test the two mode buttons. Press each one: the console tells you which
# button it was and counts the presses, and the Pico's own LED lights up
# while any button is held down.
#
# Each button connects its pin to GND. Pin.PULL_UP turns on a resistor
# inside the Pico that holds the pin at 1 while the button is up, so the
# pin reads 1 when the button is up and 0 while you press it.

from machine import Pin
from time import sleep
import config

next_button = Pin(config.NEXT_BUTTON_PIN, Pin.IN, Pin.PULL_UP)
previous_button = Pin(config.PREVIOUS_BUTTON_PIN, Pin.IN, Pin.PULL_UP)
led = Pin(config.BUILT_IN_LED_PIN, Pin.OUT)

# name, pin object, GPIO number
buttons = [
    ("NEXT", next_button, config.NEXT_BUTTON_PIN),
    ("PREVIOUS", previous_button, config.PREVIOUS_BUTTON_PIN),
]


def main():
    print("Button levels right now (1 = up, 0 = pressed):")
    for name, button, gpio in buttons:
        print("  {} button on GP{}: {}".format(name, gpio, button.value()))
        if button.value() == 0:
            print("  That button reads pressed before you touched it. Check")
            print("  that its two legs aren't both in the GND row.")
    print("Press each button. Press Ctrl+C to stop.")

    last_values = [1, 1]
    press_counts = [0, 0]
    while True:
        for i in range(len(buttons)):
            name, button, gpio = buttons[i]
            value = button.value()
            if value != last_values[i]:
                if value == 0:
                    press_counts[i] += 1
                    print("{} button (GP{}) pressed. Presses: {}".format(
                        name, gpio, press_counts[i]))
                else:
                    print("{} button released".format(name))
                last_values[i] = value
        # The LED is on while either button is held down
        led.value(next_button.value() == 0 or previous_button.value() == 0)
        # Checking 50 times a second is fast enough to catch every press, and
        # slow enough to skip the tiny bounces a button makes as it closes.
        sleep(0.02)


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
finally:
    led.off()
