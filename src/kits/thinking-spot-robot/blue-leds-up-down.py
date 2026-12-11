from machine import Pin
import time
import config

# The blue LEDs on the GPIO pins this robot doesn't use (see config.py)
blue_led_pins = config.BLUE_LED_PINS
number_leds = len(blue_led_pins)
led_ports = []
delay = .05

# create a list of the ports
for i in range(number_leds):
   led_ports.append(Pin(blue_led_pins[i], Pin.OUT))

# loop forever
while True:
    # blue up
    for i in range(0, number_leds):
        led_ports[i].high()
        time.sleep(delay)
        led_ports[i].low()
    # blue down
    for i in range(number_leds - 1, 0, -1):
        led_ports[i].high()
        time.sleep(delay)
        led_ports[i].low()