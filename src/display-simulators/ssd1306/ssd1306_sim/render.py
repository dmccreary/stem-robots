"""Turn captured SSD1306 frames into PNG and GIF images."""

from PIL import Image

WHITE = (255, 255, 255)
GLASS = (8, 8, 12)          # an unlit OLED pixel is not quite black
BEZEL = (70, 70, 78)


def frame_image(data, size, scale=4, fg=WHITE, bg=GLASS, plain=False):
    """One frame (MONO_VLSB bytes, as the driver sends it) as an RGB image."""
    w, h = size
    img = Image.new("RGB", (w, h), bg)
    px = img.load()
    for y in range(h):
        row = (y >> 3) * w
        bit = 1 << (y & 7)
        for x in range(w):
            if data[row + x] & bit:
                px[x, y] = fg
    img = img.resize((w * scale, h * scale), Image.NEAREST)
    if plain:
        return img
    # a thin bezel and a margin of dark glass, like the real module
    margin, edge = 3 * scale, max(2, scale // 2)
    framed = Image.new("RGB", (img.width + 2 * (margin + edge),
                               img.height + 2 * (margin + edge)), BEZEL)
    framed.paste(Image.new("RGB", (img.width + 2 * margin,
                                   img.height + 2 * margin), bg), (edge, edge))
    framed.paste(img, (edge + margin, edge + margin))
    return framed


def save(frames, size, path, frame_ms=800, **look):
    """Save one frame as a PNG, or several as an animated GIF."""
    images = [frame_image(f, size, **look) for f in frames]
    path = str(path)
    if path.lower().endswith(".gif"):
        images[0].save(path, save_all=True, append_images=images[1:],
                       duration=frame_ms, loop=0)
    else:
        if len(images) != 1:
            raise ValueError("several frames need a .gif file name")
        images[0].save(path)
    return path
