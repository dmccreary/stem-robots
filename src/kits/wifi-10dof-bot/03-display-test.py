# Lesson 3: draw "Hello World!" on the OLED display.
NAME = "03-display-test.py"
VERSION = "1.0"
print("{} v{}".format(NAME, VERSION))

import config

oled = config.init_display()

oled.fill(0)                      # erase the screen
oled.text("Hello World!", 16, 28) # words, then x and y
oled.show()                       # nothing appears until show()
