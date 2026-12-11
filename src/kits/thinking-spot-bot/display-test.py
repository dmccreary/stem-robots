# Test the OLED display: write a message and scroll it across the screen.

import config

oled = config.init_display()

def main():
    while True:
        for y in range(config.DISPLAY_HEIGHT - 10):
            oled.text('Hello Dan', 0, y, 1)
            for x in range(config.DISPLAY_WIDTH):
                oled.scroll(1, 0)
                oled.show()

try:
    main()
except KeyboardInterrupt:
    print('Got ctrl-c')
finally:
    oled.fill(0)
    oled.show()
