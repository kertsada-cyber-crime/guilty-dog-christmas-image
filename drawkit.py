#!/usr/bin/env python3
"""drawkit — shared drawing toolkit for the Guilty Dog Christmas picture.

This module holds the small building blocks the scene is painted with:
the colour swatches, the supersampling scale, and the thin wrappers around
Pillow's ImageDraw that let the rest of the code work in plain 1024-unit
coordinates while the canvas itself is rendered at twice that size.

Nothing in here knows about the dog, the tree, or the ruined dinner. It
only knows how to scale numbers, blend two colours, and stamp simple
shapes (rounded boxes, ellipses, polygons, lines, arcs, wobbly blobs and
leaves) onto a drawing surface. The scene functions in gen_image.py do
all the composition; they call into this kit for every primitive.
"""

import math

# The canvas is painted at twice the final resolution and shrunk at the
# end, which smooths the edges. Every helper below multiplies its
# coordinates by this factor before handing them to Pillow.
S = 2
W = H = 1024

# ---- colour swatches -------------------------------------------------------
# Wall and floor
WALL_TOP = (252, 238, 208)
WALL_BOT = (238, 210, 164)
WOOD = (176, 124, 70)
WOOD_DARK = (138, 94, 48)
WOOD_LINE = (116, 76, 38)
CREAM = (250, 238, 210)
# The dog's coat, from deep shadow to pale muzzle
FUR = (216, 158, 74)
FUR_DARK = (178, 120, 44)
FUR_LIGHT = (245, 214, 160)
FUR_PALE = (252, 236, 200)
EAR = (190, 130, 52)
NOSE = (92, 58, 36)
EYE_BROWN = (110, 72, 32)
PINK_INNER = (232, 164, 150)
# Cranberry sauce, the star evidence of the crime
SAUCE = (178, 32, 44)
SAUCE_DARK = (138, 20, 34)
SAUCE_LIGHT = (214, 62, 70)
# Dinner leftovers
GRAVY = (146, 96, 44)
TURKEY = (166, 104, 52)
TURKEY_DARK = (128, 74, 34)
TURKEY_LIGHT = (202, 140, 84)
# Christmas greenery and decorations
TREE = (46, 110, 62)
TREE_DARK = (30, 84, 46)
TREE_LIGHT = (72, 142, 84)
HOLLY = (52, 122, 58)
BERRY = (198, 40, 48)
GOLD = (228, 178, 72)
WINE = (128, 24, 48)
# Shared neutrals
OUTLINE = (58, 38, 22)
WHITE = (255, 255, 255)


def sc(v):
    """Scale one scene coordinate up to canvas pixels."""
    return int(round(v * S))


def lerp(a, b, t):
    """Blend colour `a` into colour `b`; `t` runs from 0 to 1."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def rrect(d, box, radius, **kw):
    """Draw a rounded rectangle, given in scene coordinates."""
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(radius), **kw)


def ell(d, box, **kw):
    """Draw an ellipse inside `box`, given in scene coordinates."""
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def poly(d, pts, **kw):
    """Draw a polygon through `pts`, given in scene coordinates."""
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def line(d, pts, width, **kw):
    """Draw a polyline through `pts` with the given scene width."""
    d.line([(sc(x), sc(y)) for x, y in pts], width=sc(width), **kw)


def arc(d, box, start, end, width, **kw):
    """Draw an arc inside `box`, angles in degrees, scene width."""
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
          start, end, width=sc(width), **kw)


def rot_ellipse_pts(cx, cy, rx, ry, angle_deg, n=48):
    """Sample points around a rotated ellipse, centred at (`cx`, `cy`).

    `rx`/`ry` are the two radii before rotation, `angle_deg` turns the
    whole ellipse clockwise in scene space, and `n` is how many points
    make up the outline. The result is a list of scene coordinates ready
    for poly(); it is how plates, platters and bowls get their tilted
    elliptical rims.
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


def blob(d, cx, cy, rx, ry, fill, outline=None, w=3):
    """Stamp a lumpy organic blob — an ellipse with a wavy edge.

    The wobble comes from two sine ripples layered onto the radius, so
    each blob looks hand-splashed rather than geometrically perfect.
    Used for gravy puddles, sauce splats and wine spills.
    """
    pts = []
    n = 36
    for i in range(n):
        t = 2 * math.pi * i / n
        bump = 1.0 + 0.10 * math.sin(3 * t + 1.2) + 0.06 * math.sin(7 * t)
        pts.append((cx + rx * bump * math.cos(t),
                    cy + ry * bump * math.sin(t)))
    if outline:
        poly(d, pts, fill=fill, outline=outline)
    else:
        poly(d, pts, fill=fill)


def sauce_blob(d, cx, cy, rx, ry, color, alpha=235):
    """Stamp a cranberry-sauce smear: a bumpy blob in `color` at `alpha`.

    This is exactly the same call as blob(d, cx, cy, rx, ry,
    color + (alpha,)); the wrapper only spells out the translucency at
    each call site, so the muzzle, cheek and paw smears in the scene read
    as sauce instead of as raw RGBA tuples.
    """
    blob(d, cx, cy, rx, ry, color + (alpha,))


def leaf(d, cx, cy, length, width, angle_deg, fill, outline=OUTLINE):
    """Draw one pointed leaf centred at (`cx`, `cy`).

    The leaf points along `angle_deg`, is `length` long tip-to-base and
    `width` wide at its fattest point. Its edge is traced with a sine
    curve on each side, meeting at a sharp tip and a narrow base, so it
    reads as a holly leaf rather than a plain oval.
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
    poly(d, pts, fill=fill, outline=outline)
