# Hardware configuration for the RPM Lab kit.
#
# A bare Raspberry Pi Pico on a breadboard drives one geared hobby motor
# through an L293D H-bridge chip. An IR sensor on GP0 watches the wheel
# and its signal turns on and off as the wheel turns. The pot on ADC0 sets
# the speed. Every lesson imports this file instead of
# repeating pin numbers, so the whole kit's wiring lives in one place.
#
# These are the kit's default wiring choices. If your breadboard uses
# different GPIO pins, change them here and every lesson follows along.

# ---------------------------------------------------------------------------
# Motor driver (L293D, channel 1)
# ---------------------------------------------------------------------------
# L293D pin 2 (IN1) and pin 7 (IN2) take 3.3V logic from the Pico.
# L293D pin 1 (EN1,2) is tied HIGH to 5V so the channel is always enabled;
# we control speed by sending PWM to IN1 (forward) or IN2 (reverse), the
# same forward/reverse PWM pattern the robot kits in this repo use.
MOTOR_FORWARD_PIN = 14   # -> L293D pin 2 (IN1)
MOTOR_REVERSE_PIN = 15   # -> L293D pin 7 (IN2)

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
