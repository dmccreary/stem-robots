"""SSD1306 display simulator: runs a kit's real MicroPython programs in
ordinary Python, through the kit's own lib/ssd1306.py driver, and captures
every screen the driver sends. See ../README.md."""

from . import hardware, render, runner, state  # noqa: F401
