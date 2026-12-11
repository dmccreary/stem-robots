"""Fake MicroPython hardware modules, so a kit's real programs run in Python.

install() puts these into sys.modules:

    machine      Pin, PWM, I2C, SPI, Timer, ADC. SPI.write() of more than one
                 byte is a screen of pixels from the display driver: it is
                 saved as a frame.
    utime/time   a fake clock. sleep() moves it forward instead of waiting.
    framebuf     the pixel-exact copy in framebuf.py
    neopixel     MicroPython's built-in NeoPixel class; write() is recorded
    VL53L0X      a fake distance sensor that hands out the readings you give
                 it, one per read(). Each read() takes 33 ms, like the real
                 sensor's measurement in continuous mode. 'ERR' makes that
                 read fail with OSError. When the readings run out, the
                 simulator presses Stop (KeyboardInterrupt), so the
                 program's own cleanup code runs and draws its last screen.
    micropython  const() and friends
    ustruct, ubinascii, urandom, ujson   the matching Python modules

The kit's own lib/ssd1306.py is NOT faked: it runs unchanged and sends its
buffer over the fake SPI bus, so the frames are exactly what a Pico sends.
"""

import binascii
import json
import random
import struct
import sys
import time as _time
import types

from . import framebuf, state


class Stop(Exception):
    """Raised when the program reaches its time limit."""


# ---------------------------------------------------------------------------
# The fake clock
# ---------------------------------------------------------------------------
SCREEN_MS = 2.5     # a full SSD1306 redraw over SPI, measured on a real robot
SENSOR_MS = 33      # one VL53L0X measurement in continuous mode


def advance(ms):
    state.ms += ms
    if state.limit is not None and state.ms >= state.limit:
        state.limit = None          # stop once, then let cleanup code finish
        raise Stop


def sleep(seconds):
    advance(seconds * 1000)


def sleep_ms(ms):
    advance(ms)


def sleep_us(us):
    advance(us / 1000)


def ticks_ms():
    return int(state.ms)


def ticks_us():
    return int(state.ms * 1000)


def ticks_diff(a, b):
    return a - b


def ticks_add(a, b):
    return a + b


# ---------------------------------------------------------------------------
# machine
# ---------------------------------------------------------------------------
class Pin:
    IN, OUT, OPEN_DRAIN, ALT = 0, 1, 2, 3
    PULL_UP, PULL_DOWN = 1, 2
    IRQ_FALLING, IRQ_RISING = 4, 8

    def __init__(self, id, mode=-1, pull=-1, value=None, **kw):
        self.id = id
        self._value = 0 if value is None else int(bool(value))
        state.pins[id] = self

    def init(self, mode=-1, pull=-1, value=None, **kw):
        if value is not None:
            self._value = int(bool(value))

    def value(self, v=None):
        if v is None:
            return self._value
        self._value = int(bool(v))

    __call__ = value

    def on(self):
        self._value = 1

    def off(self):
        self._value = 0

    high, low = on, off

    def toggle(self):
        self._value ^= 1

    def irq(self, *a, **kw):
        return None


class PWM:
    def __init__(self, pin, freq=None, duty_u16=None, **kw):
        self.pin = pin
        self._freq = freq or 1000
        self._duty = duty_u16 or 0

    def freq(self, f=None):
        if f is None:
            return self._freq
        self._freq = f

    def duty_u16(self, d=None):
        if d is None:
            return self._duty
        self._duty = d

    def deinit(self):
        self._duty = 0


class I2C:
    def __init__(self, *a, **kw):
        pass

    def scan(self):
        return list(state.i2c_devices)

    def readfrom_mem(self, addr, reg, n, **kw):
        return bytes(n)

    def readfrom(self, addr, n, *a):
        return bytes(n)

    def writeto_mem(self, *a, **kw):
        pass

    def writeto(self, *a, **kw):
        return 1

    def writevto(self, *a, **kw):
        return 1


class SPI:
    def __init__(self, *a, **kw):
        pass

    def init(self, *a, **kw):
        pass

    def write(self, buf):
        # The SSD1306 driver sends each command as one byte and the whole
        # screen as one long write: that long write is a frame.
        if len(buf) > 1:
            state.frames.append((state.ms, bytes(buf)))
            advance(SCREEN_MS)

    def read(self, n, write=0):
        return bytes(n)

    def readinto(self, buf, write=0):
        pass

    def write_readinto(self, out, into):
        self.write(out)


class Timer:
    PERIODIC, ONE_SHOT = 1, 0

    def __init__(self, *a, **kw):
        pass

    def init(self, *a, **kw):
        pass

    def deinit(self):
        pass


class ADC:
    def __init__(self, *a, **kw):
        pass

    def read_u16(self):
        return 0


# ---------------------------------------------------------------------------
# neopixel (MicroPython's built-in module)
# ---------------------------------------------------------------------------
class NeoPixel:
    ORDER = (1, 0, 2, 3)        # the wire wants GRB; programs use RGB

    def __init__(self, pin, n, bpp=3, timing=1):
        self.pin = pin
        self.n = n
        self.bpp = bpp
        self.buf = bytearray(n * bpp)
        self._colors = [(0,) * bpp for _ in range(n)]

    def __len__(self):
        return self.n

    def __setitem__(self, i, color):
        color = tuple(color)
        self._colors[i] = color
        for k in range(self.bpp):
            self.buf[i * self.bpp + self.ORDER[k]] = color[k]

    def __getitem__(self, i):
        return self._colors[i]

    def fill(self, color):
        for i in range(self.n):
            self[i] = color

    def write(self):
        state.neopixels.append((state.ms, list(self._colors)))


# ---------------------------------------------------------------------------
# VL53L0X time-of-flight distance sensor
# ---------------------------------------------------------------------------
class VL53L0X:
    def __init__(self, i2c, address=0x29, *a, **kw):
        if state.sensor_missing:
            raise OSError(110)      # ETIMEDOUT, what a missing sensor gives

    def start(self, *a, **kw):
        pass

    def stop(self):
        pass

    def read(self):
        advance(SENSOR_MS)
        if not state.distances:
            if state.distances_given:
                raise KeyboardInterrupt     # out of readings: press Stop
            return 8190                     # the sensor's "nothing in range"
        reading = state.distances.pop(0)
        if reading == "ERR":
            raise OSError(5)                # EIO: the sensor didn't answer
        return reading

    def __getattr__(self, name):            # any other driver method: no-op
        return lambda *a, **kw: None


# ---------------------------------------------------------------------------
# Installing the fakes
# ---------------------------------------------------------------------------
def _module(name, **attrs):
    m = types.ModuleType(name)
    m.__dict__.update(attrs)
    sys.modules[name] = m
    return m


_installed = False


def install():
    global _installed
    if _installed:
        return
    _installed = True

    clock = dict(sleep=sleep, sleep_ms=sleep_ms, sleep_us=sleep_us,
                 ticks_ms=ticks_ms, ticks_us=ticks_us,
                 ticks_diff=ticks_diff, ticks_add=ticks_add,
                 time=lambda: int(state.ms // 1000))
    _module("utime", **clock)
    # Programs (and lib/ssd1306.py) also use plain "import time", which is
    # Python's real module: give it MicroPython's clock functions.
    for name, fn in clock.items():
        if name != "time":
            setattr(_time, name, fn)

    _module("machine", Pin=Pin, PWM=PWM, I2C=I2C, SoftI2C=I2C, SPI=SPI,
            SoftSPI=SPI, Timer=Timer, ADC=ADC,
            freq=lambda *a: 125_000_000, reset=lambda: None,
            unique_id=lambda: b"\x00" * 8)
    sys.modules["framebuf"] = framebuf
    _module("neopixel", NeoPixel=NeoPixel)
    _module("VL53L0X", VL53L0X=VL53L0X)
    _module("micropython", const=lambda x: x, native=lambda f: f,
            viper=lambda f: f, mem_info=lambda *a: None,
            opt_level=lambda *a: 0)
    sys.modules["ustruct"] = struct
    sys.modules["ubinascii"] = binascii
    sys.modules["urandom"] = random
    sys.modules["ujson"] = json
