# Shared helper code for the WiFi 10-DOF Bot: sensors and motors.
import math
import time
from machine import Pin, PWM
import config
from l3gd20 import L3GD20
from lsm303dlhc import LSM303DLHC
from bmp180 import BMP180


class Sensors:
    def __init__(self):
        i2c = config.init_i2c()
        self.gyro = L3GD20(i2c, config.GYRO_I2C_ADDRESS)
        self.accel_mag = LSM303DLHC(i2c, config.ACCEL_I2C_ADDRESS, config.MAG_I2C_ADDRESS)
        self.barometer = BMP180(i2c, config.BMP180_I2C_ADDRESS)
        time.sleep_ms(200)  # give the sensors time to take a first reading

    def read(self):
        """Return one set of readings as a dictionary."""
        ax, ay, az = self.accel_mag.read_accel_g()
        mx, my, mz = self.accel_mag.read_mag_gauss()
        temperature, pressure = self.barometer.read()
        return {
            # pitch and roll: how far the robot is tipped, in degrees
            "pitch": math.degrees(math.atan2(-ax, math.sqrt(ay * ay + az * az))),
            "roll": math.degrees(math.atan2(ay, az)),
            # heading: compass direction. Only correct when the robot is level,
            # and not yet calibrated for the magnets in the motors.
            "heading": math.degrees(math.atan2(my, mx)) % 360,
            "turn_rate": self.gyro.read_dps()[2],
            "temperature": temperature,
            "pressure": pressure,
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
