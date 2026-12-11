# Collision Avoidance Demo for Cytron Maker Pi RP2040 board
# Version 3.0 with startup sounds and NeoPixel feedback

from machine import Pin,PWM
from utime import sleep
import ssd1306
import random
import VL53L0X
from neopixel import Neopixel
import framebuf

# 0 = standby splash screen, 1 = collision avoidance
mode = 0
# key parameters
POWER_LEVEL = 35000 # min is 20000 max is 65025
TURN_DISTANCE = 25 # distnce we decide to turn - try 20
REVERSE_TIME = .4 # how long we backup
TURN_TIME = .4 # how long we turn
MAX_DIST = 200

# The Piezo Buzzer is on GP22
buzzer=PWM(Pin(22))

# Motor Pins are A: 8,9 and B: 10,11
RIGHT_FORWARD_PIN = 8
RIGHT_REVERSE_PIN = 9
LEFT_FORWARD_PIN = 11
LEFT_REVERSE_PIN = 10
# our PWM objects
right_forward = PWM(Pin(RIGHT_FORWARD_PIN))
right_reverse = PWM(Pin(RIGHT_REVERSE_PIN))
left_forward = PWM(Pin(LEFT_FORWARD_PIN))
left_reverse = PWM(Pin(LEFT_REVERSE_PIN))

NUMBER_PIXELS = 2
STATE_MACHINE = 0
NEOPIXEL_PIN = 18

# The Neopixels on the Maker Pi RP2040 are the GRB variety, not RGB
strip = Neopixel(NUMBER_PIXELS, STATE_MACHINE, NEOPIXEL_PIN, "GRB")
strip.brightness(100)

sda=machine.Pin(16)
scl=machine.Pin(17)
i2c=machine.I2C(0,sda=sda, scl=scl, freq=400000)

WIDTH = 128
HEIGHT = 64
SCK=machine.Pin(2)
SDL=machine.Pin(3)
spi=machine.SPI(0,baudrate=100000,sck=SCK, mosi=SDL)
CS = machine.Pin(0)
DC = machine.Pin(1)
RES = machine.Pin(5)
oled = ssd1306.SSD1306_SPI(WIDTH, HEIGHT, spi, DC, RES, CS)

# Create a VL53L0X object
tof = VL53L0X.VL53L0X(i2c)

red = (255, 0, 0)
orange = (255, 60, 0) # Gamma corrected from G=128 to be less like yellow
yellow = (255, 150, 0)
green = (0, 255, 0)
blue = (0, 0, 255)
indigo = (75, 0, 130) # purple?
purple = (75, 0, 130)
violet = (138, 43, 226) # mostly pink
cyan = (0, 255, 255)
lightgreen = (100, 255, 100)
white = (128, 128, 128) # not too bright
pink = (255, 128, 128)
color_names = ('red', 'orange', 'yellow', 'green', 'blue', 'indigo', 'violet', 'cyan', 'lightgreen', 'white')
num_colors = len(color_names)
colors = (red, orange, yellow, green, blue, indigo, violet, cyan, lightgreen, white, pink)

# The Maker Pi RP2040 has 13 fantastic blue GPIO status LEDs
unused_blue_led_pins = [2,3,4,6,7,26,27,28]
number_leds = len(unused_blue_led_pins)
led_ports = []
delay = .05

# The Thinking Spot logo: a tree growing out of an open book
# 64, 64, framebuf.MONO_VLSB
thinking_spot_logo_byte_array = bytearray(
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x80\xc0\xc0\xc0\xa0\x30\x70\xf0\xf0\xf0\xf0\xde\xbe\x0c'
    b'\x80\xb8\xb8\xb8\x98\x28\x60\x70\x70\x70\x60\x20\x80\x80\x80\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x60\x70\x78\x38\xf0\xe4\xec\xde\xdf\x5b\xeb\xf3\xf2\x06\xce\xee\xff\xfd\x41\xe4\xff'
    b'\xff\x9f\xc7\xe7\xf3\x01\x8c\x9e\x1f\x3f\xf8\x7f\xbf\xc3\xff\xfd\xdc\xec\x64\x70\x70\x60\x40\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x40\x60\x70\x73\xf3\xf7\xdf\xdf\xbe\x38\xba\xf7\xcf\xee\xe0\xe1\x89\x98\x33\x67\xcf\x87\xb3\x78\x3d\xdd'
    b'\x84\x83\x77\xf7\xf3\xef\x0f\x07\x1e\x3e\x7f\x90\xd9\xbd\x3d\x4f\x60\xe4\xee\x7f\x5f\x9f\x1e\xdc\xd8\xc0\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x86\xdb\xff\x5c\xdc\xed\xfd\xed\x2c\x0e\x6f\x7d\xf9\xf3\xb3\x8d\x2f\x3e\x7e\x74\x41\x0f\xff\xfe\xfc\xf1'
    b'\xc3\xc7\xf7\xf8\x3c\x0e\x86\xdb\xfd\xfc\xbb\xbb\x11\x00\x0e\xce\xef\xe7\xc0\xf1\x3f\x3f\xb7\xe7\x95\xf1\x63\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x1c\xee\xfe\x76\x32\x03\x13\x1f\x1f\x3c\x3b\x7b\x7b\x7b\x79\x70\x35\x05\x09\x3b\xf0\xf1\xff\xff\xff'
    b'\xff\xff\xff\xe1\xe0\x37\x13\xdb\xcb\xc9\xe9\xe1\xf0\xf8\xbc\x3c\x3c\x3c\x3c\x3e\x17\x3f\x77\xf5\xed\x1d\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xff\xff\xff'
    b'\xff\xff\xff\xc3\x00\x00\x00\x00\x00\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x80\x80\x80\x80\x80\xc0\xc0\x80\xa0\xb8\x3f\x3f\x7f\x7f\xff'
    b'\xff\x7f\x7f\x3f\x3e\xb8\xb0\x80\xc0\xc0\xc0\x80\x80\x80\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x10\x18\x18\x1c\x1c\x1c\x04\x06\x06\x17\x17\x17\x17\x17\x13\x13\x13\x13\x13\x13\x13\x13\x13\x13\x37\x66\x4c'
    b'\x4c\x46\x67\x37\x13\x13\x13\x13\x13\x13\x13\x13\x13\x13\x17\x17\x17\x16\x16\x06\x06\x0c\x1c\x1c\x18\x18\x10\x00\x00\x00\x00\x00')
fbi = framebuf.FrameBuffer(thinking_spot_logo_byte_array, 64, 64, framebuf.MONO_VLSB)

# create a list of the ports
for i in range(number_leds):
   led_ports.append(machine.Pin(unused_blue_led_pins[i], machine.Pin.OUT))

blue_led_counter = 0
def blue_leds_up_down():
    global blue_led_counter
    for i in range(0, number_leds):
        led_ports[i].high()
        sleep(delay)
        led_ports[i].low()
    # blue down
    for i in range(number_leds - 1, 0, -1):
        led_ports[i].high()
        sleep(delay)
        led_ports[i].low()
    blue_led_counter += 1
    blue_led_counter = blue_led_counter % number_leds

def turn_motor_on(pwm):
   pwm.duty_u16(POWER_LEVEL)

def turn_motor_off(pwm):
   pwm.duty_u16(0)

def forward():
    turn_motor_on(right_forward)
    turn_motor_on(left_forward)
    turn_motor_off(right_reverse)
    turn_motor_off(left_reverse)
    strip.set_pixel(0, green)
    strip.set_pixel(1, green)
    strip.show()

def reverse():
    turn_motor_on(right_reverse)
    turn_motor_on(left_reverse)
    turn_motor_off(right_forward)
    turn_motor_off(left_forward)
    strip.set_pixel(0, purple)
    strip.set_pixel(1, purple)
    strip.show()

def turn_right():
    turn_motor_on(right_forward)
    turn_motor_on(left_reverse)
    turn_motor_off(right_reverse)
    turn_motor_off(left_forward)
    strip.set_pixel(0, red)
    strip.set_pixel(1, red)
    strip.show()
    play_turn_right()
    
def turn_left():
    turn_motor_on(right_reverse)
    turn_motor_on(left_forward)
    turn_motor_off(right_forward)
    turn_motor_off(left_reverse)
    strip.set_pixel(0, blue)
    strip.set_pixel(1, blue)
    strip.show()
    play_turn_left()

def stop():
    turn_motor_off(right_forward)
    turn_motor_off(right_reverse)
    turn_motor_off(left_forward)
    turn_motor_off(left_reverse)
    strip.set_pixel(0, yellow)
    strip.set_pixel(1, yellow)
    strip.show()

def sound_off():
    buzzer.duty_u16(0)
    
# play a frequence for a given time and go off
def playnote(frequency, time):
    buzzer.duty_u16(1000)
    buzzer.freq(frequency)
    # time.sleep(time)
    sleep(0.1)
    sound_off() # always turn off sound after note
    
def play_no_signal():
    playnote(100, 0.1)

def play_turn():
    playnote(500, .1)
 
def playtone(frequency):
    buzzer.duty_u16(1000)
    buzzer.freq(frequency)
   
def rest(time):
    sound_off()
    sleep(time)
    
def play_startup():
    playnote(600, 0.2)
    rest(0.05)
    playnote(600, 0.2)
    rest(.05)
    playnote(600, 0.2)
    rest(0.1)
    playnote(800, 0.4)
    
def play_no_signal():
    playnote(300, 0.1)

def play_turn_right():
    playnote(500, 0.1)
    
def play_turn_left():
    playnote(700, 0.1)

# The Maker Pi RP2040 has 13 fantastic blue GPIO status LEDs
# remove 0, 1, 2 and 3 for the I2C busees and remove 26,27 and 28 for the pots
#blue_led_pins = [4,  5,  6,  7, 16, 17]
# dist_scale =    [2, 4, 6, 8, 10, 13, 16, 20, 25, 35, 50, 75, 100]
#dist_scale =    [4, 8, 16, 24, 50]

#number_leds = len(blue_led_pins)
#distance_per_led = (MAX_DIST - TURN_DISTANCE) / number_leds
#led_ports = []
# time for each LED to display
delay = .05

# time of flight calibration parameters
zero_dist = 65 # distance measure when an object is about 1/2 cm away
max_dist = 350 # max distance we are able to read
scale_factor = .2

# create a list of the ports
#for i in range(number_leds):
#   led_ports.append(machine.Pin(blue_led_pins[i], machine.Pin.OUT))

# Create a VL53L0X object
tof = VL53L0X.VL53L0X(i2c)

# get the normalized time-of-flight distance
def get_distance():
    global zero_dist, scale_factor
    tof_distance = tof.read()
    if tof_distance > max_dist:
        return tof_distance
    # if our current time-of-flight distance is lower than our zero distance then reset the zero distance
    if tof_distance < zero_dist:
        zero_dist = tof_distance
    return  int((tof_distance - zero_dist) * scale_factor)

def led_show_dist(in_distance):
    global number_leds, distance_per_led 
    for led_index in range(0, number_leds):
        val = TURN_DISTANCE + led_index * distance_per_led
        if in_distance > val:
            led_ports[led_index].high()
        else:
            led_ports[led_index].low()

LED_DELAY = .08
def run_lights():
    for i in range(0, number_leds):
        led_ports[i].high()
        strip.set_pixel(0, colors[i])
        strip.set_pixel(1, colors[i])
        strip.show()
        sleep(LED_DELAY)
        led_ports[i].low()
    # blue down
    for i in range(number_leds - 1, 0, -1):
        led_ports[i].high()
        strip.set_pixel(0, colors[i])
        strip.set_pixel(1, colors[i])
        strip.show()
        sleep(LED_DELAY)
        led_ports[i].low()
# start our time-of-flight sensor

def update_display():
    oled.fill(0)
    oled.text("Thinking Spot", 0, 0)
    oled.text("P1:", 0, 20)
    oled.text(str(tof.read()), 40, 20)
    oled.show()

def update_splash(distance):
    oled.fill(0)
    oled.blit(fbi, 64, 0)
    oled.text("The", 0, 0)
    oled.text("Thinking", 0, 10)
    oled.text("Spot", 0, 20)
    oled.text("Standby", 0, 44)
    if distance < MAX_DIST:
        oled.text("Dist:", 0, 54)
        oled.text(str(distance), 40, 54)
    else:
        oled.text("No Signal", 0, 54)
    oled.show()

def wheel(pos):
    # Input a value 0 to 255 to get a color value.
    # The colours are a transition r - g - b - back to r.
    if pos < 0 or pos > 255:
        return (0, 0, 0)
    if pos < 85:
        return (255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (0, 255 - pos * 3, pos * 3)
    pos -= 170
    return (pos * 3, 0, 255 - pos * 3)

color_cycle = 0
def cycle_neopixels():
    global color_cycle
    for i in range(0, NUMBER_PIXELS):
        # print(wheel(counter))
        strip.set_pixel(i, wheel(color_cycle))
    strip.show()
    color_cycle += 1
    color_cycle = color_cycle % 255

# loop forever
def main():
    global valid_distance, mode
    while True:
        distance = get_distance()
        # standby splash until distance is under 3
        if (mode == 0) and (distance > 3):
            update_splash(distance)
            cycle_neopixels()
            # blue_leds_up_down()
            sleep(.01)
            # if we get a low reading start
            if distance < 3: mode = 1
        
        if distance > MAX_DIST:
            # only print if we used to have a valid distance
            if valid_distance == 1:
                print('no signal')
                play_no_signal()
            valid_distance = 0
        # we have a valid distance
        if (mode == 1):
            print(distance)
            if distance < TURN_DISTANCE:    
                # back up for a bit
                reverse()
                sleep(REVERSE_TIME)
                # turn in a random direction
                if random.random() > .5:
                    print('turning right')
                    turn_right()
                else:
                    print('turning left')
                    turn_left()
                sleep(TURN_TIME)
                # continue going forward
                forward()
            else:
                print('forward')
                forward()
            valid_distance = 1
            #led_show_dist(distance)
        sleep(0.05)

# startup
#run_lights()
#tof.start()
#play_startup()
valid_distance = 1

# This allows us to stop the sound by doing a Stop or Control-C which is a keyboard intrrupt
print('Running Collision Avoidence with Time-of-Flight Sensor Version 3.0')

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    # Optional cleanup code
    print('turning off sound')
    sound_off()
    print('turning off motors')
    stop()
    tof.stop()
