"""A pixel-exact, pure-Python copy of MicroPython's framebuf module.

The kit's own lib/ssd1306.py subclasses framebuf.FrameBuffer and sends
self.buffer to the display, so this class works on a real bytearray in the
same memory layout MicroPython uses. Every drawing method follows
MicroPython's extmod/modframebuf.c step for step (clipping, line stepping,
scroll order, text), so a program drawn here produces the same bytes it
would on a Pico. text() uses MicroPython's own 8x8 font, read off a real
board by dump_font.py.

Supported formats: MONO_VLSB (SSD1306 displays), MONO_HLSB and MONO_HMSB.
ellipse() and poly() are not implemented; they raise NotImplementedError.
"""

from . import state

MONO_VLSB = 0
RGB565 = 1
GS4_HMSB = 2
MONO_HLSB = 3
MONO_HMSB = 4
GS2_HMSB = 5
GS8 = 6

_MONO = (MONO_VLSB, MONO_HLSB, MONO_HMSB)


def _font():
    try:
        from .font import FONT
    except ImportError:
        raise RuntimeError(
            "ssd1306_sim/font.py is missing. Plug in a Pico running MicroPython "
            "and run dump_font.py to read the 8x8 font off it.") from None
    return FONT


class FrameBuffer:
    def __init__(self, buffer, width, height, format, stride=None):
        if format not in _MONO:
            raise ValueError("this simulator only supports MONO_VLSB, "
                             "MONO_HLSB and MONO_HMSB framebuffers")
        if stride is None:
            stride = width
        if format in (MONO_HLSB, MONO_HMSB):
            stride = (stride + 7) & ~7      # whole bytes per row, as MicroPython does
        self.buf = buffer
        self.width = width
        self.height = height
        self.format = format
        self.stride = stride
        # A FrameBuffer subclass with a show() method is a display driver
        # (like lib/ssd1306.py's SSD1306). Remember its size so captured
        # frames can be decoded.
        if hasattr(self, "show"):
            state.display_size = (width, height)

    # --- one pixel ----------------------------------------------------------
    def _set(self, x, y, c):
        if self.format == MONO_VLSB:
            i = (y >> 3) * self.stride + x
            bit = y & 7
        else:
            i = (x + y * self.stride) >> 3
            bit = 7 - (x & 7) if self.format == MONO_HLSB else x & 7
        if c & 1:
            self.buf[i] |= 1 << bit
        else:
            self.buf[i] &= ~(1 << bit) & 0xFF

    def _get(self, x, y):
        if self.format == MONO_VLSB:
            return (self.buf[(y >> 3) * self.stride + x] >> (y & 7)) & 1
        i = (x + y * self.stride) >> 3
        bit = 7 - (x & 7) if self.format == MONO_HLSB else x & 7
        return (self.buf[i] >> bit) & 1

    def pixel(self, x, y, c=None):
        if 0 <= x < self.width and 0 <= y < self.height:
            if c is None:
                return self._get(x, y)
            self._set(x, y, c)
        return None

    # --- rectangles and lines ----------------------------------------------
    def fill_rect(self, x, y, w, h, c):
        if (h < 1 or w < 1 or x + w <= 0 or y + h <= 0
                or y >= self.height or x >= self.width):
            return
        xend = min(self.width, x + w)
        yend = min(self.height, y + h)
        x = max(x, 0)
        y = max(y, 0)
        for yy in range(y, yend):
            for xx in range(x, xend):
                self._set(xx, yy, c)

    def fill(self, c):
        if self.format == MONO_VLSB and self.height % 8 == 0 and self.stride == self.width:
            value = 0xFF if c & 1 else 0x00
            for i in range(self.width * self.height // 8):
                self.buf[i] = value
        else:
            self.fill_rect(0, 0, self.width, self.height, c)

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, f=False):
        if f:
            self.fill_rect(x, y, w, h, c)
        else:
            self.fill_rect(x, y, w, 1, c)
            self.fill_rect(x, y + h - 1, w, 1, c)
            self.fill_rect(x, y, 1, h, c)
            self.fill_rect(x + w - 1, y, 1, h, c)

    def line(self, x1, y1, x2, y2, c):
        dx = x2 - x1
        sx = 1 if dx > 0 else -1
        dx = abs(dx)
        dy = y2 - y1
        sy = 1 if dy > 0 else -1
        dy = abs(dy)
        steep = dy > dx
        if steep:
            x1, y1 = y1, x1
            dx, dy = dy, dx
            sx, sy = sy, sx
        e = 2 * dy - dx
        for _ in range(dx):
            if steep:
                if 0 <= y1 < self.width and 0 <= x1 < self.height:
                    self._set(y1, x1, c)
            elif 0 <= x1 < self.width and 0 <= y1 < self.height:
                self._set(x1, y1, c)
            while e >= 0:
                y1 += sy
                e -= 2 * dx
            x1 += sx
            e += 2 * dy
        if 0 <= x2 < self.width and 0 <= y2 < self.height:
            self._set(x2, y2, c)

    def ellipse(self, *args):
        raise NotImplementedError("ellipse() is not in this simulator yet")

    def poly(self, *args):
        raise NotImplementedError("poly() is not in this simulator yet")

    # --- text -------------------------------------------------------------
    def text(self, s, x0, y0, c=1):
        # Like extmod/modframebuf.c: only a str or bytes is accepted (a Pico
        # refuses oled.text(42, ...)), the text is drawn one UTF-8 byte at a
        # time (so "é" is two blocks), and a zero byte ends it.
        if isinstance(s, str):
            data = s.encode()
        elif isinstance(s, bytes):
            data = s
        else:
            raise TypeError(f"can't convert '{type(s).__name__}' object to str implicitly")
        font = _font()
        for code in data:
            if code == 0:
                break
            if code < 32 or code > 127:
                code = 127
            glyph = font[(code - 32) * 8:(code - 32) * 8 + 8]
            for j in range(8):
                x = x0 + j
                if 0 <= x < self.width:
                    column = glyph[j]
                    y = y0
                    while column:
                        if column & 1 and 0 <= y < self.height:
                            self._set(x, y, c)
                        column >>= 1
                        y += 1
            x0 += 8

    # --- moving pixels ----------------------------------------------------
    def scroll(self, xstep, ystep):
        if xstep < 0:
            sx, xend, dx = 0, self.width + xstep, 1
        else:
            sx, xend, dx = self.width - 1, xstep - 1, -1
        if ystep < 0:
            y, yend, dy = 0, self.height + ystep, 1
        else:
            y, yend, dy = self.height - 1, ystep - 1, -1
        while y != yend:
            x = sx
            while x != xend:
                self._set(x, y, self._get(x - xstep, y - ystep))
                x += dx
            y += dy

    def blit(self, source, x, y, key=-1, palette=None):
        if isinstance(source, tuple):
            source = FrameBuffer(*source)
        if (x >= self.width or y >= self.height
                or -x >= source.width or -y >= source.height):
            return
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = max(0, -x), max(0, -y)
        x0end = min(self.width, x + source.width)
        y0end = min(self.height, y + source.height)
        while y0 < y0end:
            cx1 = x1
            for cx0 in range(x0, x0end):
                col = source._get(cx1, y1)
                if palette is not None:
                    col = palette._get(col, 0)
                if col != key:
                    self._set(cx0, y0, col)
                cx1 += 1
            y1 += 1
            y0 += 1

    # MicroPython lets bytes(fb) read the buffer, which tests rely on.
    def __buffer__(self, flags):
        return memoryview(self.buf)

    def __bytes__(self):
        return bytes(self.buf)
