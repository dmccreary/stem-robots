# Show The Thinking Spot logo and name on the OLED display.
# The picture itself lives in logo.py, shared with main.py.

import config
import logo

oled = config.init_display()
oled.fill(0)
logo.draw(oled)
oled.show()
