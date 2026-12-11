# Hardware configuration for the Thinking Spot Robot
#
# A Cytron Maker Pi RP2040 robot with two drive motors, two NeoPixels, a
# piezo speaker, an SSD1306 SPI OLED display, and a VL53L0X time-of-flight
# distance sensor.
#
# Every program in this folder imports this file instead of repeating pin
# numbers, so the robot's wiring is described in exactly one place. If you
# rewire the robot, change the numbers here and every program follows along.

# ---------------------------------------------------------------------------
# Motor driver (H-bridge on GP8-GP11)
# ---------------------------------------------------------------------------
# The right motor is on the M1 connector (GP8/GP9) and the left motor is on
# M2 (GP10/GP11). If a wheel spins backwards when it should go forward, swap
# that motor's FORWARD and REVERSE pin numbers here.
RIGHT_FORWARD_PIN = 8
RIGHT_REVERSE_PIN = 9
LEFT_FORWARD_PIN = 11
LEFT_REVERSE_PIN = 10
MAX_POWER_LEVEL = 65025
# This robot has always run its motors at the RP2040's default PWM frequency
# (125 MHz / 65536 = 1907 Hz). The programs set it explicitly so the motors
# behave the same even if a newer MicroPython picks a different default.
# (The other robot kits use 50 Hz.)
MOTOR_PWM_FREQUENCY = 1907

# ---------------------------------------------------------------------------
# NeoPixel LEDs
# ---------------------------------------------------------------------------
# Programs drive these with MicroPython's built-in neopixel.NeoPixel. The
# LEDs on the Maker Pi RP2040 want their colors in GRB order; the built-in
# driver already sends them that way, so programs always use (red, green, blue).
NEOPIXEL_PIN = 18
NUMBER_NEOPIXELS = 2

# ---------------------------------------------------------------------------
# Piezo speaker
# ---------------------------------------------------------------------------
SPEAKER_PIN = 22

# ---------------------------------------------------------------------------
# I2C bus 0 - VL53L0X time-of-flight distance sensor
# ---------------------------------------------------------------------------
I2C_BUS = 0
I2C_SDA_PIN = 16
I2C_SCL_PIN = 17
I2C_FREQUENCY = 400000
TIME_OF_FLIGHT_I2C_ADDRESS = 41     # 0x29
# Time-of-flight calibration (the sensor reads in millimeters).
# Even with a finger touching it, this robot's sensor reads 70 mm, so the
# programs subtract this to get the real distance. Every sensor is a little
# different: run tof-display-test.py, touch the sensor with a finger, and put
# the "Smallest" number here.
TOF_ZERO_DISTANCE = 70
# Readings above this mean nothing is in range, so the programs look out to
# (350 - 70) / 10 = 28 cm.
TOF_MAX_DISTANCE = 350

# ---------------------------------------------------------------------------
# SSD1306 SPI OLED display (128x64)
# ---------------------------------------------------------------------------
DISPLAY_WIDTH = 128
DISPLAY_HEIGHT = 64
SPI_BUS = 0
# lib/ssd1306.py switches the bus to 10 MHz before every write, so that is
# the speed the display really runs at. Redrawing the whole screen takes
# about 2.5 ms (measured on this robot).
SPI_BAUDRATE = 10000000
SCL_PIN = 2   # SPI clock (labeled SCL on the display)
SDA_PIN = 3   # SPI data out, MOSI (labeled SDA on the display)
CS_PIN = 0
DC_PIN = 1
RES_PIN = 5
# The display never sends data back, but SPI0 still claims a MISO pin. If
# that pin ever lands on GP16 -- the distance sensor's SDA line -- every
# sensor read times out (tested on this robot). Naming the free pin GP4 makes
# sure it can't. Don't remove this line.
SPI_MISO_PIN = 4

# ---------------------------------------------------------------------------
# Blue GPIO status LEDs
# ---------------------------------------------------------------------------
# The Maker Pi RP2040 has a blue LED on 13 of its GPIO pins. Most of those
# pins are busy (display GP0-GP5, I2C GP16-GP17), so only these five are free
# for programs to blink. Turning a busy pin into an LED output would cut it
# off from its device.
BLUE_LED_PINS = (6, 7, 26, 27, 28)


def init_display():
    """Start the SPI bus and the SSD1306 and return the display object.

    The driver is imported here, not at the top of this file, so programs
    that don't use the display (like the motor tests) don't need it."""
    from machine import Pin, SPI
    import ssd1306
    spi = SPI(SPI_BUS, baudrate=SPI_BAUDRATE, sck=Pin(SCL_PIN),
              mosi=Pin(SDA_PIN), miso=Pin(SPI_MISO_PIN))
    return ssd1306.SSD1306_SPI(DISPLAY_WIDTH, DISPLAY_HEIGHT, spi,
                               Pin(DC_PIN), Pin(RES_PIN), Pin(CS_PIN))
