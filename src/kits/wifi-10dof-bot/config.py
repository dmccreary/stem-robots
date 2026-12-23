# Hardware configuration for the WiFi 10-DOF Bot: a Raspberry Pi Pico W on a
# Cytron Robo Pico board, a 128x64 SSD1306 SPI OLED display, and a 10-DOF
# sensor module (L3GD20 gyro, LSM303DLHC accelerometer + magnetometer, and
# BMP180 temperature/pressure sensor).
#
# Wi-Fi name and password live in secrets.py, not here.

from machine import Pin, SPI, I2C, SoftI2C

# ---------------------------------------------------------------------------
# Motors (Robo Pico: M1 = GP8/GP9, M2 = GP10/GP11)
# ---------------------------------------------------------------------------
# "Forward" means toward the display.
RIGHT_FORWARD_PIN = 8
RIGHT_REVERSE_PIN = 9
LEFT_FORWARD_PIN = 11
LEFT_REVERSE_PIN = 10
MOTOR_PWM_FREQUENCY = 50
DRIVE_POWER = 30000      # out of 65535
TURN_POWER = 22000

# ---------------------------------------------------------------------------
# Robo Pico built-in parts
# ---------------------------------------------------------------------------
BUTTON_PIN = 20          # reads 0 while pressed
NEOPIXEL_PIN = 18
NUMBER_NEOPIXELS = 2
SPEAKER_PIN = 22

# ---------------------------------------------------------------------------
# 10-DOF sensor on the Robo Pico Grove 4 port
# ---------------------------------------------------------------------------
# SoftI2C is used because the hardware I2C block failed on this module in
# the 9-dof-imu kit, while SoftI2C worked on the same wires.
I2C_SDA_PIN = 16
I2C_SCL_PIN = 17
I2C_FREQUENCY = 100000

GYRO_I2C_ADDRESS = 0x6B
ACCEL_I2C_ADDRESS = 0x19
MAG_I2C_ADDRESS = 0x1E
BMP180_I2C_ADDRESS = 0x77

# ---------------------------------------------------------------------------
# VL53L0X time-of-flight distance sensor (Robo Pico Grove 6 port)
# ---------------------------------------------------------------------------
TOF_I2C_BUS = 1
TOF_SDA_PIN = 26         # data
TOF_SCL_PIN = 27         # clock
TOF_I2C_ADDRESS = 0x29
TOF_MAX_MM = 2000        # readings past this mean nothing is in range
# What the sensor reads with a finger touching it. We subtract it so that
# touching reads 0. Each sensor differs, so measure yours.
TOF_ZERO_MM = 60

# ---------------------------------------------------------------------------
# 128x64 SSD1306 OLED display (SPI bus 0, standard kit wire harness)
# ---------------------------------------------------------------------------
DISPLAY_WIDTH = 128
DISPLAY_HEIGHT = 64
SPI_BUS = 0
SPI_BAUDRATE = 1000000
SCL_PIN = 2    # SPI clock
SDA_PIN = 3    # SPI data (MOSI)
RES_PIN = 4
DC_PIN = 5
CS_PIN = 6
# The display never sends data back, but SPI0 still claims a MISO pin. The
# default is GP16, which is our sensor's data line! Park it on unused GP0.
MISO_PIN = 0


def init_i2c():
    """Return the I2C bus that the 10-DOF sensor is on."""
    return SoftI2C(sda=Pin(I2C_SDA_PIN), scl=Pin(I2C_SCL_PIN), freq=I2C_FREQUENCY)


def init_distance():
    """Start the distance sensor. Its read() method returns millimeters."""
    import VL53L0X
    i2c = I2C(TOF_I2C_BUS, sda=Pin(TOF_SDA_PIN), scl=Pin(TOF_SCL_PIN))
    sensor = VL53L0X.VL53L0X(i2c, TOF_I2C_ADDRESS)
    sensor.start()
    return sensor


def init_display():
    """Start the SPI bus and return the OLED display."""
    import ssd1306
    spi = SPI(SPI_BUS, baudrate=SPI_BAUDRATE, sck=Pin(SCL_PIN), mosi=Pin(SDA_PIN),
              miso=Pin(MISO_PIN))
    oled = ssd1306.SSD1306_SPI(DISPLAY_WIDTH, DISPLAY_HEIGHT, spi,
                               Pin(DC_PIN), Pin(RES_PIN), Pin(CS_PIN))
    # The driver switches SPI to 10 MHz on its own. That can garble the picture
    # over jumper wires, so set our slower speed and start the display again.
    oled.rate = SPI_BAUDRATE
    oled.init_display()
    return oled
