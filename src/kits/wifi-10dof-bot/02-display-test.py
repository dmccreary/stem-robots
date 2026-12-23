# Lesson 2: draw text and shapes on the OLED display.
import config

oled = config.init_display()

oled.fill(0)                      # erase the screen
oled.rect(0, 0, 128, 64, 1)       # border around the whole screen
oled.text("WiFi 10DOF Bot", 8, 8)
oled.text("Display works!", 8, 28)
oled.fill_rect(8, 46, 112, 10, 1)
oled.show()                       # nothing appears until show()
print("Look at the display")
