# Hardware configuration for the RPM Lab kit.
#
# A bare Raspberry Pi Pico on a breadboard drives one geared hobby motor
# through an L293D H-bridge chip (PWM on GP16). A slotted IR sensor on GP0
# counts the 20 slots of the encoder disc, the pot on ADC0 (GP26) sets the
# speed, and a round GC9A01 display on GP2-GP6 shows the RPM. Every lesson
# imports this file instead of repeating pin numbers, so the whole kit's
# wiring lives in one place.
#
# These are the kit's default wiring choices. If your breadboard uses
# different GPIO pins, change them here and every lesson follows along.

# ---------------------------------------------------------------------------
# Motor driver (L293D, channel 1)
# ---------------------------------------------------------------------------
# The motor only spins one direction, so the Pico drives just ONE L293D
# input. GP16 (Pico pin 21, the lower-right corner with USB at the top)
# sends PWM to L293D pin 2 (IN1). The other input, pin 7 (IN2), is tied to
# GND, and pin 1 (EN1,2) is tied HIGH to 5V so the channel is always on.
# More duty cycle on IN1 = more power to the motor.
MOTOR_PIN = 16           # -> L293D pin 2 (IN1)

# The robot kits use 50 Hz. A single geared motor on an L293D runs much more
# smoothly at 1 kHz, which gives steadier RPM readings, so this kit uses 1 kHz.
MOTOR_PWM_FREQUENCY = 1000
MAX_POWER_LEVEL = 65025  # full-power duty_u16 value used across this repo

# ---------------------------------------------------------------------------
# IR wheel sensor (digital output)
# ---------------------------------------------------------------------------
# A slotted "U" IR sensor straddles the 20-slot encoder disc (the black
# disc that comes with "smart car" chassis kits) on the motor shaft. Its
# signal turns on and off as each slot passes. Power it from 3.3V OUT (not
# VBUS) so its output never sends 5V into a Pico GPIO.
SPEED_SENSOR_PIN = 0     # GP0 <- IR sensor signal (DO / OUT pin)

# How many on/off pulses the sensor sees in ONE full turn of the wheel.
# One pulse per slot, and the smart car encoder disc has 20 slots. If you
# use a different disc, run 04-count-pulses.py, turn the wheel exactly once
# by hand, and put the count you see here.
PULSES_PER_REVOLUTION = 20

# Ignore a second edge that arrives sooner than this many microseconds after
# the last one. Edges can "chatter" and count twice; 2000 us still lets
# us measure up to 1500 RPM with 20 pulses per turn, far above a hobby gear motor.
DEBOUNCE_US = 2000

# ---------------------------------------------------------------------------
# Speed-control potentiometer (ADC0)
# ---------------------------------------------------------------------------
# Outer legs to 3.3V and GND, middle (wiper) leg to GP26 / ADC0.
POT_PIN = 26
# read_u16() never quite reaches 0 or 65535 on a real pot. Readings below
# this count as "off" so the motor stops cleanly at the bottom of the dial.
POT_DEAD_ZONE = 1500

# ---------------------------------------------------------------------------
# Onboard LED (blinks with each pulse in the probe lesson)
# ---------------------------------------------------------------------------
# "LED" works on both the Pico and the Pico W.
LED_PIN = "LED"

# ---------------------------------------------------------------------------
# Measurement and speed-control settings
# ---------------------------------------------------------------------------
SAMPLE_PERIOD_MS = 1000  # how long we count pulses for each RPM reading
CONTROL_PERIOD_MS = 250  # how often 07-hold-target-rpm.py adjusts power
MAX_TARGET_RPM = 150     # pot at full = this target; set just below your
                         # motor's full-power RPM from 06-rpm-vs-power.py
CONTROL_GAIN = 40        # duty_u16 change per RPM of error, each control step

# ---------------------------------------------------------------------------
# GC9A01 round display (1.28", 240x240, SPI0) -- lessons 08 and 09
# ---------------------------------------------------------------------------
# Same wiring as the other GC9A01 kits in this repo (max98357a-amp,
# smartwatch-compass-hmc5883l), so none of it collides with this kit's
# sensor (GP0), motor (GP16), or pot (GP26):
#   SCL/CLK -> GP2, SDA/MOSI -> GP3, DC -> GP4, CS -> GP5, RST -> GP6,
#   VCC -> 3V3, GND -> GND
DISPLAY_SPI_ID = 0
DISPLAY_SCK_PIN = 2
DISPLAY_MOSI_PIN = 3
DISPLAY_DC_PIN = 4
DISPLAY_CS_PIN = 5
DISPLAY_RES_PIN = 6
DISPLAY_BAUDRATE = 60_000_000
DISPLAY_WIDTH = 240
DISPLAY_HEIGHT = 240

# RGB565 colors: five bits of red, six of green, five of blue.
BLACK = 0x0000
WHITE = 0xFFFF
GREEN = 0x07E0
YELLOW = 0xFFE0
DARK_GRAY = 0x2104


def init_display():
    """Start the SPI bus and the GC9A01 and return the display object.

    The driver is imported here, not at the top of this file, so lessons
    01-07 still run on a Pico that doesn't have lib/gc9a01.py on it.
    There is no frame buffer: every drawing call goes straight to the
    glass, and there is no show() to call afterwards."""
    from machine import Pin, SPI
    import gc9a01
    spi = SPI(DISPLAY_SPI_ID, baudrate=DISPLAY_BAUDRATE,
              sck=Pin(DISPLAY_SCK_PIN), mosi=Pin(DISPLAY_MOSI_PIN))
    return gc9a01.GC9A01(
        spi,
        dc=Pin(DISPLAY_DC_PIN, Pin.OUT),
        cs=Pin(DISPLAY_CS_PIN, Pin.OUT),
        reset=Pin(DISPLAY_RES_PIN, Pin.OUT),
        rotation=0)
