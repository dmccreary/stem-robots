import config

oled = config.init_display()

while True:
    for i in range(config.DISPLAY_HEIGHT - 10):
        oled.text('Hello Dan', 0, i, 1)
        for j in range(config.DISPLAY_WIDTH):
            oled.scroll(1,0)
            oled.show()

    
    