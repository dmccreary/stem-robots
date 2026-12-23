# Driver for the BMP180 temperature and air pressure sensor. The math below
# is the calculation given in the Bosch BMP180 datasheet.
import time
import ustruct


class BMP180:
    def __init__(self, i2c, address=0x77):
        self.i2c = i2c
        self.address = address
        # Each chip has its own calibration numbers, set at the factory.
        data = i2c.readfrom_mem(address, 0xAA, 22)
        (self.ac1, self.ac2, self.ac3, self.ac4, self.ac5, self.ac6,
         self.b1, self.b2, self.mb, self.mc, self.md) = ustruct.unpack('>hhhHHHhhhhh', data)

    def _measure(self, command, wait_ms, count):
        self.i2c.writeto_mem(self.address, 0xF4, bytes([command]))
        time.sleep_ms(wait_ms)
        return int.from_bytes(self.i2c.readfrom_mem(self.address, 0xF6, count), 'big')

    def read(self):
        """Return (temperature in degrees C, pressure in hectopascals)."""
        ut = self._measure(0x2E, 5, 2)
        up = self._measure(0x34, 5, 3) >> 8

        x1 = (ut - self.ac6) * self.ac5 // 32768
        x2 = self.mc * 2048 // (x1 + self.md)
        b5 = x1 + x2
        temperature = (b5 + 8) // 16 / 10

        b6 = b5 - 4000
        x1 = self.b2 * (b6 * b6 // 4096) // 2048
        x2 = self.ac2 * b6 // 2048
        b3 = (self.ac1 * 4 + x1 + x2 + 2) // 4
        x1 = self.ac3 * b6 // 8192
        x2 = self.b1 * (b6 * b6 // 4096) // 65536
        x3 = (x1 + x2 + 2) // 4
        b4 = self.ac4 * (x3 + 32768) // 32768
        b7 = (up - b3) * 50000
        p = b7 * 2 // b4
        x1 = (p // 256) * (p // 256) * 3038 // 65536
        x2 = -7357 * p // 65536
        p += (x1 + x2 + 3791) // 16
        return temperature, p / 100
