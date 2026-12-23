# Lesson 2: a health check for the whole robot.
# Run it, then copy everything it prints when you ask for help.
# It never moves the motors and never prints your Wi-Fi name or password.
NAME = "02-probe.py"
VERSION = "2.1"
print("{} v{}".format(NAME, VERSION))

import gc
import os
import sys
import time
import machine
from machine import Pin, I2C

results = []        # (name of check, True or False)


def title(text):
    print()
    print("--- " + text + " " + "-" * (44 - len(text)))


def info(label, value):
    print("  {:<20}{}".format(label, value))


def check(label, ok, detail=""):
    results.append((label, ok))
    print("  [{}] {} {}".format("PASS" if ok else "FAIL", label, detail))


def run(section):
    """Run one section. An error is reported and the other sections still run."""
    try:
        section()
    except Exception as error:
        check(section.__name__ + " section", False, repr(error))


def microcontroller():
    title("Microcontroller")
    u = os.uname()
    info("Board", u.machine)
    info("MicroPython", u.version)
    info("Python level", "{}.{}.{}".format(*sys.version_info[:3]))
    info("CPU speed", "{} MHz".format(machine.freq() // 1000000))
    info("Unique ID", "".join("{:02x}".format(b) for b in machine.unique_id()))
    causes = {getattr(machine, n): n for n in ("PWRON_RESET", "WDT_RESET")
              if hasattr(machine, n)}
    info("Last reset", causes.get(machine.reset_cause(), machine.reset_cause()))
    # The chip has a built-in thermometer on ADC channel 4.
    volts = machine.ADC(4).read_u16() * 3.3 / 65535
    info("Chip temperature", "{:.1f} C (rough)".format(27 - (volts - 0.706) / 0.001721))


def memory():
    title("RAM")
    gc.collect()
    free, used = gc.mem_free(), gc.mem_alloc()
    info("Total", "{:.1f} KB".format((free + used) / 1024))
    info("Used", "{:.1f} KB".format(used / 1024))
    info("Free", "{:.1f} KB".format(free / 1024))

    title("Flash file storage")
    s = os.statvfs("/")
    total, free = s[0] * s[2], s[0] * s[3]
    info("Total", "{:.0f} KB".format(total / 1024))
    info("Used", "{:.0f} KB".format((total - free) / 1024))
    info("Free", "{:.0f} KB".format(free / 1024))
    check("Free storage", free > 50 * 1024, "(want more than 50 KB)")


def files():
    title("Files on the Pico (bytes)")
    for folder in ("", "lib"):
        try:
            for entry in sorted(os.ilistdir(folder or "/")):
                if entry[1] == 0x8000:      # a file, not a folder
                    path = folder + "/" + entry[0] if folder else entry[0]
                    print("  {:>7}  {}".format(os.stat(path)[6], path))
        except OSError:
            print("  no folder named", folder)
    here = os.listdir()
    info("secrets.py", "present" if "secrets.py" in here else "missing (needed for lab 13)")
    info("Compass calibrated", "yes" if "calibration.json" in here else "no (run lab 10)")


def libraries():
    title("Libraries")
    for name in ("config", "robot", "ssd1306", "l3gd20", "lsm303dlhc", "bmp180",
                 "VL53L0X", "neopixel", "network"):
        try:
            __import__(name)
            check(name, True)
        except Exception as error:
            check(name, False, repr(error))


def scan(name, bus, sda, scl):
    """Check that both wires rest high, then list the chips that answer."""
    levels = [Pin(n, Pin.IN, Pin.PULL_UP).value() for n in (sda, scl)]
    check(name + " wires", levels == [1, 1],
          "SDA GP{}={} SCL GP{}={} (1 is good)".format(sda, levels[0], scl, levels[1]))
    found = bus().scan()
    if len(found) > 20:     # every address answering means a wiring fault
        found = []
    info("Chips found", [hex(a) for a in found])
    return found


def identify(label, bus, found, address, register, expected):
    if address not in found:
        check(label, False, "no reply at " + hex(address))
        return
    try:
        value = bus.readfrom_mem(address, register, len(expected))
        check(label, value == expected, "ID " + str(value))
    except OSError as error:
        check(label, False, repr(error))


def motion_sensor():
    title("10-DOF sensor")
    import config
    found = scan("Motion bus", config.init_i2c, config.I2C_SDA_PIN, config.I2C_SCL_PIN)
    i2c = config.init_i2c()
    identify("Gyroscope", i2c, found, config.GYRO_I2C_ADDRESS, 0x0F, b'\xd4')
    identify("Magnetometer", i2c, found, config.MAG_I2C_ADDRESS, 0x0A, b'H43')
    identify("Pressure sensor", i2c, found, config.BMP180_I2C_ADDRESS, 0xD0, b'\x55')
    # The accelerometer has no ID, so write a setting and read it back.
    address = config.ACCEL_I2C_ADDRESS
    if address in found:
        i2c.writeto_mem(address, 0x20, b'\x57')
        check("Accelerometer", i2c.readfrom_mem(address, 0x20, 1) == b'\x57')
    else:
        check("Accelerometer", False, "no reply at " + hex(address))


def distance_sensor():
    title("Distance sensor")
    import config

    def bus():
        return I2C(config.TOF_I2C_BUS, sda=Pin(config.TOF_SDA_PIN), scl=Pin(config.TOF_SCL_PIN))

    found = scan("Distance bus", bus, config.TOF_SDA_PIN, config.TOF_SCL_PIN)
    check("VL53L0X", config.TOF_I2C_ADDRESS in found)


def readings():
    title("Live readings")
    from robot import Sensors, temperature_text
    sensors = Sensors()
    for key, value in sorted(sensors.read().items()):
        info(key, temperature_text(value) if key == "temperature" else "{:.1f}".format(value))
    ax, ay, az = sensors.accel_mag.read_accel_g()
    gravity = (ax * ax + ay * ay + az * az) ** 0.5
    check("Gravity", 0.8 < gravity < 1.2, "{:.2f} g (keep the robot still)".format(gravity))
    mx, my, mz = sensors.accel_mag.read_mag_gauss()
    info("Magnet x y z", "{:.2f} {:.2f} {:.2f} gauss".format(mx, my, mz))
    if min(mx, my, mz) < -3.5:
        print("  note: a magnetic axis is overloaded (lab 10 does not use z)")
    sensors.distance.stop()


def display_and_wifi():
    title("Display and Wi-Fi")
    import config
    oled = config.init_display()
    oled.fill(0)
    oled.text("Probe v" + VERSION, 0, 24)
    oled.show()
    # The display cannot answer, so look at it to be sure it works.
    info("Display", "{}x{} SPI at {} Hz - look for 'Probe'".format(
        config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT, config.SPI_BAUDRATE))
    info("Display pins", "SCL {} SDA {} RES {} DC {} CS {}".format(
        config.SCL_PIN, config.SDA_PIN, config.RES_PIN, config.DC_PIN, config.CS_PIN))
    info("Motor pins", "left {}/{}  right {}/{} (forward/reverse)".format(
        config.LEFT_FORWARD_PIN, config.LEFT_REVERSE_PIN,
        config.RIGHT_FORWARD_PIN, config.RIGHT_REVERSE_PIN))
    info("Button GP20", "pressed" if Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP).value() == 0
         else "not pressed")
    import network
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    info("Wi-Fi MAC", ":".join("{:02x}".format(b) for b in wlan.config("mac")))
    info("Wi-Fi networks", "{} in range".format(len(wlan.scan())))


for section in (microcontroller, memory, files, libraries, motion_sensor,
                distance_sensor, readings, display_and_wifi):
    run(section)

title("Summary")
failed = [label for label, ok in results if not ok]
info("Checks passed", "{} of {}".format(len(results) - len(failed), len(results)))
if failed:
    info("Failed", ", ".join(failed))
    print("TEST FAIL")
else:
    print("TEST PASS")
