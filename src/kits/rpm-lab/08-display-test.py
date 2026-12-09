# 08-display-test.py
#
# One new idea: draw on the round GC9A01 display. This confirms the
# display's seven wires before 09-rpm-gauge.py depends on them. You should
# see a white ring near the edge, "RPM LAB" in big letters, and a line of
# small text under it. Needs lib/gc9a01.py and the two vga1 font files.

import math
import config
import vga1_8x16 as FONT          # 8 x 16 pixel letters
import vga1_bold_16x32 as BIG_FONT  # 16 x 32 pixel letters

CENTER = config.DISPLAY_WIDTH // 2   # 120: the middle of the round screen

display = config.init_display()
display.fill(config.BLACK)

# A ring of 1-pixel dots, radius 110, so you can see the edge of the glass.
for degree in range(0, 360, 2):
    angle = math.radians(degree)
    x = CENTER + int(110 * math.cos(angle))
    y = CENTER + int(110 * math.sin(angle))
    display.pixel(x, y, config.WHITE)

# Center text: each BIG_FONT letter is 16 px wide, so 7 letters = 112 px.
display.text(BIG_FONT, "RPM LAB", CENTER - 56, CENTER - 32, config.GREEN, config.BLACK)
display.text(FONT, "display OK", CENTER - 40, CENTER + 10, config.WHITE, config.BLACK)

print("Done - check the display.")
