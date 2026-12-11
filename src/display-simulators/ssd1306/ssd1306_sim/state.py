"""Everything one simulated run remembers. runner.run_program() resets it."""

display_size = (128, 64)    # set by the display driver's FrameBuffer
ms = 0.0                    # the fake clock, in milliseconds
limit = None                # stop the program at this fake time
frames = []                 # (ms, bytes) for every screen the driver sends
neopixels = []              # (ms, [colors]) for every NeoPixel write()
distances = []              # readings the fake distance sensor hands out
distances_given = False     # True: when they run out, press Stop
sensor_missing = False      # True: the distance sensor never answers
i2c_devices = [0x29]        # what I2C.scan() finds
pins = {}                   # pin number -> fake Pin


def reset():
    global display_size, ms, limit, frames, neopixels, distances
    global distances_given, sensor_missing, i2c_devices, pins
    display_size = (128, 64)
    ms = 0.0
    limit = None
    frames = []
    neopixels = []
    distances = []
    distances_given = False
    sensor_missing = False
    i2c_devices = [0x29]
    pins = {}
