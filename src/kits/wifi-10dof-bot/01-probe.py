# Lesson 1: check that the Pico can find the 10-DOF sensor.
import config

i2c = config.init_i2c()
found = i2c.scan()
print("Found:", [hex(address) for address in found])


def check(name, address, register, expected):
    """Read an ID register and compare it with the value we expect."""
    if address not in found:
        print(name, "- MISSING")
        return False
    value = i2c.readfrom_mem(address, register, len(expected))
    ok = value == expected
    print(name, "- OK" if ok else "- unexpected ID " + str(value))
    return ok


results = [
    check("Gyroscope (L3GD20)", config.GYRO_I2C_ADDRESS, 0x0F, b'\xd4'),
    check("Magnetometer (LSM303DLHC)", config.MAG_I2C_ADDRESS, 0x0A, b'H43'),
    check("Pressure sensor (BMP180)", config.BMP180_I2C_ADDRESS, 0xD0, b'\x55'),
]

# The accelerometer has no ID register, so we write a setting and read it back.
if config.ACCEL_I2C_ADDRESS in found:
    i2c.writeto_mem(config.ACCEL_I2C_ADDRESS, 0x20, b'\x57')
    ok = i2c.readfrom_mem(config.ACCEL_I2C_ADDRESS, 0x20, 1) == b'\x57'
else:
    ok = False
print("Accelerometer (LSM303DLHC)", "- OK" if ok else "- FAILED")
results.append(ok)

# The distance sensor is on its own pair of wires.
from machine import Pin, I2C
tof_bus = I2C(config.TOF_I2C_BUS, sda=Pin(config.TOF_SDA_PIN), scl=Pin(config.TOF_SCL_PIN))
ok = config.TOF_I2C_ADDRESS in tof_bus.scan()
print("Distance sensor (VL53L0X)", "- OK" if ok else "- MISSING")
results.append(ok)

print("TEST PASS" if all(results) else "TEST FAIL")
