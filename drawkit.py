#!/usr/bin/env python3
"""drawkit — the low-level painting helpers behind the Guilty Dog
Christmas picture.

Nothing in this file knows about the scene itself: no dog, no tree,
no wrecked dinner lives here. What lives here is the shared vocabulary
the painters in gen_image.py and scenekit.py speak — the palette, the
supersampling factor, and a set of slim wrappers over Pillow's
ImageDraw that accept plain 1024-unit scene coordinates and translate
them onto a canvas rendered at double size.

Paint at 2x, shrink at the end: that is the whole trick for smooth
edges, and every helper below performs the same coordinate conversion
before it touches Pillow.
"""

import math

# The finished picture measures 1024 units on a side, but it is painted
# on a canvas twice as large and downscaled when done, which softens
# every edge. Each helper below multiplies scene coordinates by this
# factor before handing them to Pillow.
SCALE = 2
WIDTH = HEIGHT = 1024

# ---- palette ---------------------------------------------------------------
# Room: walls and boards
WALL_LIGHT = (252, 238, 208)
WALL_SHADE = (238, 210, 164)
WOOD_MID = (176, 124, 70)
WOOD_DEEP = (138, 94, 48)
WOOD_GRAIN = (116, 76, 38)
CREAM_TONE = (250, 238, 210)
# The dog: coat tones running from dark shade to pale muzzle
FUR_MAIN = (216, 158, 74)
FUR_SHADOW = (178, 120, 44)
FUR_SOFT = (245, 214, 160)
FUR_CREAM = (252, 236, 200)
EAR_TONE = (190, 130, 52)
NOSE_TONE = (92, 58, 36)
EYE_TONE = (110, 72, 32)
PINK_TONE = (232, 164, 150)
# Cranberry sauce, the damning evidence
SAUCE_MAIN = (178, 32, 44)
SAUCE_DEEP = (138, 20, 34)
SAUCE_BRIGHT = (214, 62, 70)
# The ruined dinner
GRAVY_TONE = (146, 96, 44)
TURKEY_MAIN = (166, 104, 52)
TURKEY_DEEP = (128, 74, 34)
TURKEY_SOFT = (202, 140, 84)
# Tree, holly and baubles
TREE_MAIN = (46, 110, 62)
TREE_DEEP = (30, 84, 46)
TREE_SOFT = (72, 142, 84)
HOLLY_TONE = (52, 122, 58)
BERRY_TONE = (198, 40, 48)
GOLD_TONE = (228, 178, 72)
WINE_TONE = (128, 24, 48)
# Neutrals shared by the whole picture
OUTLINE_TONE = (58, 38, 22)
WHITE_TONE = (255, 255, 255)


def scale_xy(v):
    """Convert one scene coordinate into canvas pixels."""
    return int(round(v * SCALE))


def blend_color(a, b, t):
    """Mix colour `a` toward colour `b`; `t` goes from 0 to 1."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def oval(d, box, **kw):
    """Paint an ellipse filling `box`, in scene coordinates."""
    d.ellipse([scale_xy(box[0]), scale_xy(box[1]), scale_xy(box[2]),
               scale_xy(box[3])], **kw)


def round_box(d, box, radius, **kw):
    """Paint a rectangle with rounded corners, in scene coordinates."""
    d.rounded_rectangle([scale_xy(box[0]), scale_xy(box[1]),
                         scale_xy(box[2]), scale_xy(box[3])],
                        radius=scale_xy(radius), **kw)


def polygon_shape(d, pts, **kw):
    """Paint a polygon through `pts`, in scene coordinates."""
    d.polygon([(scale_xy(x), scale_xy(y)) for x, y in pts], **kw)


def stroke(d, pts, width, **kw):
    """Paint a polyline through `pts`, `width` in scene units."""
    d.line([(scale_xy(x), scale_xy(y)) for x, y in pts],
           width=scale_xy(width), **kw)


def curve(d, box, start, end, width, **kw):
    """Paint an arc inside `box`; angles in degrees, scene width."""
    d.arc([scale_xy(box[0]), scale_xy(box[1]), scale_xy(box[2]),
           scale_xy(box[3])], start, end, width=scale_xy(width), **kw)


def rotated_oval_points(cx, cy, rx, ry, angle_deg, n=48):
    """Return points tracing a tilted ellipse around (`cx`, `cy`).

    `rx` and `ry` are the radii before tilting, `angle_deg` rotates the
    whole shape clockwise in scene space, and `n` sets how many points
    trace the rim. The points come back as scene coordinates, ready to
    hand to polygon_shape(); plates, platters and bowls get their
    slanted rims this way.
    """
    a = math.radians(angle_deg)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return pts


def splat(d, cx, cy, rx, ry, fill, outline=None, w=3):
    """Stamp a lumpy organic splat — an ellipse with a rippled rim.

    Two sine ripples ride on the radius, so every splat looks
    hand-splashed instead of geometrically neat. Puddles of gravy,
    smears of sauce and spilled wine all come from this one helper.
    """
    pts = []
    n = 36
    for i in range(n):
        t = 2 * math.pi * i / n
        bump = 1.0 + 0.10 * math.sin(3 * t + 1.2) + 0.06 * math.sin(7 * t)
        pts.append((cx + rx * bump * math.cos(t),
                    cy + ry * bump * math.sin(t)))
    if outline:
        polygon_shape(d, pts, fill=fill, outline=outline)
    else:
        polygon_shape(d, pts, fill=fill)


def sauce_splat(d, cx, cy, rx, ry, color, alpha=235):
    """Stamp a cranberry-sauce smear: a bumpy splat in `color` at `alpha`.

    This is exactly the same call as splat(d, cx, cy, rx, ry,
    color + (alpha,)); the wrapper only spells out the translucency at
    each call site, so the muzzle, cheek and paw smears in the scene read
    as sauce instead of as raw RGBA tuples.
    """
    splat(d, cx, cy, rx, ry, color + (alpha,))


def leaf_shape(d, cx, cy, length, width, angle_deg, fill,
               outline=OUTLINE_TONE):
    """Paint a single pointed leaf centred on (`cx`, `cy`).

    The leaf runs along `angle_deg`, stretches `length` from tip to
    base, and swells to `width` at its widest point. A sine curve
    traces each flank, joining at a sharp tip and a narrow base, which
    is what makes it read as holly rather than a plain oval.
    """
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    tip = (cx + dx * length / 2, cy + dy * length / 2)
    base = (cx - dx * length / 2, cy - dy * length / 2)
    pts = [tip]
    for i in range(1, 6):
        t = i / 6.0
        w = width * math.sin(math.pi * t) * 0.5
        pts.append((base[0] + dx * length * t + px * w,
                    base[1] + dy * length * t + py * w))
    pts.append(base)
    for i in range(5, 0, -1):
        t = i / 6.0
        w = width * math.sin(math.pi * t) * 0.5
        pts.append((base[0] + dx * length * t - px * w,
                    base[1] + dy * length * t - py * w))
    polygon_shape(d, pts, fill=fill, outline=outline)
