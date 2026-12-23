# Shared helper code for the WiFi 10-DOF Bot: sensors and motors.
import json
import math
import time
from machine import Pin, PWM
import config
from l3gd20 import L3GD20
from lsm303dlhc import LSM303DLHC
from bmp180 import BMP180


def load_compass_calibration():
    """Return the numbers saved by lesson 10, or ones that change nothing."""
    try:
        with open("calibration.json") as f:
            return json.load(f)
    except OSError:
        return {"x_offset": 0, "y_offset": 0, "x_radius": 1, "y_radius": 1}


def temperature_text(celsius, width=16):
    """Degrees F first, then degrees C if it fits in width characters."""
    fahrenheit = celsius * 9 / 5 + 32
    text = "{:.1f}F".format(fahrenheit)
    both = "{} {:.1f}C".format(text, celsius)
    return both if len(both) <= width else text


def angle_change(old, new):
    """Degrees from one heading to another: right is +, left is -."""
    return (new - old + 180) % 360 - 180


class Sensors:
    def __init__(self):
        i2c = config.init_i2c()
        self.gyro = L3GD20(i2c, config.GYRO_I2C_ADDRESS)
        self.accel_mag = LSM303DLHC(i2c, config.ACCEL_I2C_ADDRESS, config.MAG_I2C_ADDRESS)
        self.barometer = BMP180(i2c, config.BMP180_I2C_ADDRESS)
        self.distance = config.init_distance()
        self.calibration = load_compass_calibration()
        time.sleep_ms(200)  # give the sensors time to take a first reading

    def heading(self):
        """Compass direction in degrees: 0 north, 90 east. Keep the robot level."""
        mx, my, mz = self.accel_mag.read_mag_gauss()
        # Remove the motors' push, then make both directions the same size.
        c = self.calibration
        mx = (mx - c["x_offset"]) / c["x_radius"]
        my = (my - c["y_offset"]) / c["y_radius"]
        return math.degrees(math.atan2(my, mx)) % 360

    def read(self):
        """Return one set of readings as a dictionary."""
        ax, ay, az = self.accel_mag.read_accel_g()
        temperature, pressure = self.barometer.read()
        millimeters = self.distance.read()
        return {
            # pitch and roll: how far the robot is tipped, in degrees
            "pitch": math.degrees(math.atan2(-ax, math.sqrt(ay * ay + az * az))),
            "roll": math.degrees(math.atan2(ay, az)),
            # heading: compass direction. Only correct when the robot is level,
            # and best after calibrating with lesson 10.
            "heading": self.heading(),
            "turn_rate": self.gyro.read_dps()[2],
            "temperature": temperature,
            "pressure": pressure,
            # centimeters to the thing in front, or -1 if nothing is in range
            "distance": max(0, millimeters - config.TOF_ZERO_MM) / 10 if millimeters <= config.TOF_MAX_MM else -1,
        }


class Motors:
    def __init__(self):
        self.pins = [PWM(Pin(n)) for n in (
            config.LEFT_FORWARD_PIN, config.LEFT_REVERSE_PIN,
            config.RIGHT_FORWARD_PIN, config.RIGHT_REVERSE_PIN)]
        for pwm in self.pins:
            pwm.freq(config.MOTOR_PWM_FREQUENCY)
        self.stop()

    def _set(self, *powers):
        for pwm, power in zip(self.pins, powers):
            pwm.duty_u16(power)

    def forward(self, power=config.DRIVE_POWER):
        self._set(power, 0, power, 0)

    def turn_right(self, power=config.TURN_POWER):
        self._set(power, 0, 0, power)

    def turn_left(self, power=config.TURN_POWER):
        self._set(0, power, power, 0)

    def stop(self):
        self._set(0, 0, 0, 0)


def wait_for_button():
    """Wait until button GP20 is pressed and let go, then pause one second."""
    button = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)
    while button.value() == 1:
        time.sleep_ms(20)
    while button.value() == 0:
        time.sleep_ms(20)
    time.sleep(1)  # time to move your hand away
