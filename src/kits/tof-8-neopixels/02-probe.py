# 02-probe.py
#
# Check the VL53L0X time-of-flight sensor's wiring before any other program
# depends on it. The probe:
#   1. prints facts about the Pico (MicroPython version, memory, flash)
#   2. checks that the I2C wires on GP12 and GP13 rest at 1 (high)
#   3. scans I2C bus 0 (SDA = GP12, SCL = GP13) for devices
#   4. if the sensor isn't found, scans again with the two wires swapped,
#      to catch the most common wiring mistake
#   5. reads the chip's ID number to prove it really is a VL53L0X
#   6. takes one distance reading
#
# Read the messages it prints. Each check says OK or tells you what to fix.

import sys
import os
import gc
from machine import Pin, I2C, SoftI2C
from time import sleep
import config

MODEL_ID_REGISTER = 0xC0
MODEL_ID_EXPECTED = 0xEE   # every VL53L0X answers 0xEE here
REVISION_REGISTER = 0xC2

# Other sensors from the parts bin, by the I2C address they answer at.
# If the probe finds one of these instead of the VL53L0X, the wrong sensor
# is plugged into the breadboard.
KNOWN_CHIPS = {
    0x1E: "HMC5883L compass",
    0x3C: "SSD1306 OLED display (I2C version)",
    0x44: "SHT40 or SHT31 temperature and humidity sensor",
    0x68: "MPU6050 motion sensor or DS3231 clock",
    0x76: "BME280 or BMP280 pressure sensor",
    0x77: "BME280, BMP280 or BMP180 pressure sensor",
}


def heading(title):
    print()
    print("=" * 50)
    print(title)
    print("=" * 50)


def board_info():
    heading("Board")
    print("MicroPython:", sys.implementation.version)
    print("Board      :", os.uname().machine)
    gc.collect()
    print("Free RAM   : {:.1f} KB".format(gc.mem_free() / 1024))
    fs = os.statvfs("/")
    print("Free flash : {:.1f} KB of {:.1f} KB".format(
        fs[0] * fs[3] / 1024, fs[0] * fs[2] / 1024))


def check_idle_levels():
    # The sensor board has its own pull-up resistors, so with power on, both
    # I2C wires should rest at 1. A 0 here means the wire is shorted to GND,
    # or the sensor has no power.
    heading("I2C wire levels (should both be 1)")
    sda_level = Pin(config.I2C_SDA_PIN, Pin.IN).value()
    scl_level = Pin(config.I2C_SCL_PIN, Pin.IN).value()
    print("GP{} (SDA): {}".format(config.I2C_SDA_PIN, sda_level))
    print("GP{} (SCL): {}".format(config.I2C_SCL_PIN, scl_level))
    if sda_level and scl_level:
        print("OK")
    else:
        print("PROBLEM: a wire is stuck at 0. Check the sensor's VIN and GND")
        print("wires, and that SDA/SCL aren't touching a GND row.")


def show_addresses(found):
    if found:
        print("Found:", ", ".join("0x{:02X} ({})".format(a, a) for a in found))
    else:
        print("Found: nothing")


def scan_hardware_bus():
    heading("Scan I2C bus {}: SDA = GP{}, SCL = GP{}".format(
        config.I2C_BUS, config.I2C_SDA_PIN, config.I2C_SCL_PIN))
    i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
              scl=Pin(config.I2C_SCL_PIN), freq=100000)
    found = i2c.scan()
    show_addresses(found)
    return i2c, found


def scan_swapped_wires():
    # The hardware I2C bus can't swap SDA and SCL, but a software ("bit
    # banged") bus can use any two pins. If the sensor answers here, the two
    # wires are swapped on the breadboard.
    heading("Scan again with the wires swapped: SDA = GP{}, SCL = GP{}".format(
        config.I2C_SCL_PIN, config.I2C_SDA_PIN))
    i2c = SoftI2C(sda=Pin(config.I2C_SCL_PIN), scl=Pin(config.I2C_SDA_PIN),
                  freq=100000)
    found = i2c.scan()
    show_addresses(found)
    return found


def check_chip_id(i2c):
    heading("Chip ID")
    model = i2c.readfrom_mem(config.TOF_I2C_ADDRESS, MODEL_ID_REGISTER, 1)[0]
    revision = i2c.readfrom_mem(config.TOF_I2C_ADDRESS, REVISION_REGISTER, 1)[0]
    print("Model ID: 0x{:02X} (a VL53L0X says 0x{:02X})".format(
        model, MODEL_ID_EXPECTED))
    print("Revision: 0x{:02X}".format(revision))
    if model == MODEL_ID_EXPECTED:
        print("OK: this is a VL53L0X")
        return True
    print("PROBLEM: something answers at 0x29, but it isn't a VL53L0X.")
    return False


def test_reading():
    heading("One distance reading")
    try:
        import VL53L0X
    except ImportError:
        print("lib/VL53L0X.py isn't on the Pico yet. Run upload-code.sh.")
        return
    i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
              scl=Pin(config.I2C_SCL_PIN), freq=config.I2C_FREQUENCY)
    tof = VL53L0X.VL53L0X(i2c, config.TOF_I2C_ADDRESS)
    tof.start()
    sleep(0.1)
    distance = tof.read()
    tof.stop()
    print("Raw distance:", distance, "mm")
    if distance == 0 or distance >= config.TOF_NO_TARGET:
        print("(That means nothing is in front of the sensor.)")
    print("OK: the sensor is measuring. Next, try 03-buttons-test.py.")


def main():
    board_info()
    check_idle_levels()
    i2c, found = scan_hardware_bus()

    if config.TOF_I2C_ADDRESS in found:
        print("OK: the VL53L0X answers at 0x{:02X}".format(config.TOF_I2C_ADDRESS))
        if check_chip_id(i2c):
            test_reading()
        return

    swapped = scan_swapped_wires()
    heading("Result")
    if config.TOF_I2C_ADDRESS in swapped:
        print("The sensor works, but its SDA and SCL wires are swapped.")
        print("Move the sensor's SDA wire to GP{} and its SCL wire to GP{}.".format(
            config.I2C_SDA_PIN, config.I2C_SCL_PIN))
    elif found or swapped:
        print("Something answers, but not at 0x29, so it isn't the VL53L0X.")
        for address in found + swapped:
            if address in KNOWN_CHIPS:
                print("0x{:02X} usually means: {}".format(address, KNOWN_CHIPS[address]))
        print("Check that the sensor on the breadboard is the VL53L0X.")
    else:
        print("No device answered on GP12/GP13. Check that:")
        print("  - VIN goes to 3V3 OUT (pin 36) and GND goes to a GND pin")
        print("  - SDA goes to GP12 (pin 16) and SCL goes to GP13 (pin 17)")
        print("  - every jumper wire is pushed all the way into the breadboard")


try:
    main()
except KeyboardInterrupt:
    print("Stopped")
