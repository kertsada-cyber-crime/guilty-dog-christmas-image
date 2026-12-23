#!/usr/bin/env python3
"""scenekit — a few self-contained scene painters for the Guilty Dog
Christmas picture.

These three painters used to live inside gen_image.py; they moved here
so the picture's composition file stays focused on the big pieces (the
room, the tree, the toppled table, the wrecked dinner, the dog and the
sign). Each one still works in the same plain 1024-unit scene space
and still draws through the helpers in drawkit.py, so moving them
changes nothing about the finished pixels.

What lives here:

- paint_fairy_lights — the two drooping strings of coloured bulbs
  along the top of the picture, with a soft warm halo around them.
- paint_paw_trail — the three red paw prints that lead from the mess
  on the floor across to where the dog is sitting.
- paint_vignette — the gentle darkening toward the corners that
  pulls the eye into the middle of the scene.
"""

from PIL import Image, ImageDraw, ImageFilter

from drawkit import (
    HEIGHT, OUTLINE_TONE, SAUCE_DEEP, SAUCE_MAIN, WIDTH, oval, scale_xy,
    stroke,
)


def paint_fairy_lights(img):
    """Hang two sagging strings of coloured bulbs across the top."""
    pen = ImageDraw.Draw(img)
    # each string sags in the middle; 33 sample points trace the curve
    for (left, right, sag) in [(0, 512, 70), (512, 1024, 70)]:
        swag = []
        for i in range(33):
            t = i / 32.0
            x = left + (right - left) * t
            y = 26 + sag * 4 * t * (1 - t)
            swag.append((x, y))
        stroke(pen, swag, 3, fill=(90, 60, 30))
        palette = [(255, 90, 90), (255, 200, 80), (120, 220, 120),
                   (120, 180, 255), (255, 150, 220)]
        for i, (x, y) in enumerate(swag):
            if i % 3 == 0:
                bulb = palette[(i // 3) % len(palette)]
                oval(pen, (x - 8, y + 2, x + 8, y + 18), fill=bulb,
                    outline=OUTLINE_TONE)
    # a faint warm halo around every bulb, blurred so it melts into the wall
    halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    halo_pen = ImageDraw.Draw(halo)
    for (left, right, sag) in [(0, 512, 70), (512, 1024, 70)]:
        for i in range(33):
            t = i / 32.0
            x = left + (right - left) * t
            y = 26 + sag * 4 * t * (1 - t)
            if i % 3 == 0:
                halo_pen.ellipse([scale_xy(x - 16), scale_xy(y - 4), scale_xy(x + 16), scale_xy(y + 24)],
                                 fill=(255, 220, 130, 60))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(scale_xy(8))))


def paint_paw_trail(img):
    """Stamp red paw prints from the wreckage over toward the dog."""
    pen = ImageDraw.Draw(img)
    # three prints, shrinking as they walk away from the mess
    for (x, y, s) in [(560, 900, 1.0), (610, 876, 0.9), (656, 852, 0.8)]:
        r = 10 * s
        oval(pen, (x - r, y - r * 0.8, x + r, y + r * 0.8), fill=SAUCE_MAIN,
            outline=SAUCE_DEEP)
        for (dx, dy) in [(-9, -11), (0, -14), (9, -11)]:
            tr = 3.6 * s
            oval(pen, (x + dx * s - tr, y + dy * s - tr,
                      x + dx * s + tr, y + dy * s + tr), fill=SAUCE_MAIN,
                outline=SAUCE_DEEP)


def paint_vignette(img):
    """Darken the corners a little so the middle of the scene pops."""
    shade = Image.new("L", img.size, 0)
    shade_pen = ImageDraw.Draw(shade)
    shade_pen.ellipse([scale_xy(-140), scale_xy(-140), scale_xy(WIDTH + 140), scale_xy(HEIGHT + 140)],
                      fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(scale_xy(150)))
    dark = Image.new("RGBA", img.size, (0, 0, 0, 64))
    empty = Image.new("RGBA", img.size, (0, 0, 0, 0))
    img.alpha_composite(Image.composite(empty, dark, shade))
