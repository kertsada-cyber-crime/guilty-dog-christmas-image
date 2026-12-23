#!/usr/bin/env python3
"""Draw entry.png: a golden retriever caught red-pawed beside a ruined
Christmas dinner, trying very hard to look innocent.

Left: a toppled Christmas dinner table — roast turkey on the floor, gravy
and cranberry sauce everywhere, a tipped wine glass, torn crackers, tinsel
dragged across the floor, a Christmas tree behind it. Right: the dog sits
upright, wide-eyed, ears back, a holly sprig stuck on its head, its muzzle
and BOTH front paws smeared bright red with cranberry sauce, a drumstick
bone at its paw, red paw prints trailing from the mess to the dog.
A small wooden sign at the bottom says: IT WASN'T ME.

Procedural PIL drawing, fully deterministic (no randomness, no time, no
network). Renders at 2x supersampling, downscales with LANCZOS to 1024x1024.
Run:  python3 gen_image.py   (writes entry.png next to this file)

Revision note: the cranberry-sauce smears on the muzzle, cheek and front
paws now go through the sauce_blob() helper below, which makes each smear's
alpha explicit at its call site. The helper issues exactly the same blob()
call as before, so the rendered pixels are unchanged.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

S = 2  # supersample factor
W = H = 1024

# ---- palette ---------------------------------------------------------------
WALL_TOP = (252, 238, 208)
WALL_BOT = (238, 210, 164)
WOOD = (176, 124, 70)
WOOD_DARK = (138, 94, 48)
WOOD_LINE = (116, 76, 38)
CREAM = (250, 238, 210)
FUR = (216, 158, 74)
FUR_DARK = (178, 120, 44)
FUR_LIGHT = (245, 214, 160)
FUR_PALE = (252, 236, 200)
EAR = (190, 130, 52)
NOSE = (92, 58, 36)
EYE_BROWN = (110, 72, 32)
PINK_INNER = (232, 164, 150)
SAUCE = (178, 32, 44)        # cranberry sauce red
SAUCE_DARK = (138, 20, 34)
SAUCE_LIGHT = (214, 62, 70)
GRAVY = (146, 96, 44)
TURKEY = (166, 104, 52)
TURKEY_DARK = (128, 74, 34)
TURKEY_LIGHT = (202, 140, 84)
TREE = (46, 110, 62)
TREE_DARK = (30, 84, 46)
TREE_LIGHT = (72, 142, 84)
HOLLY = (52, 122, 58)
BERRY = (198, 40, 48)
GOLD = (228, 178, 72)
WINE = (128, 24, 48)
OUTLINE = (58, 38, 22)
WHITE = (255, 255, 255)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sc(v):
    return int(round(v * S))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def rrect(d, box, radius, **kw):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(radius), **kw)


def ell(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def line(d, pts, width, **kw):
    d.line([(sc(x), sc(y)) for x, y in pts], width=sc(width), **kw)


def arc(d, box, start, end, width, **kw):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
          start, end, width=sc(width), **kw)


def rot_ellipse_pts(cx, cy, rx, ry, angle_deg, n=48):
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
    """An organic blob: ellipse with a few bumps."""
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
    """A cranberry-sauce smear: a bumpy blob in `color` at the given alpha.

    Exactly the same drawing call as blob(d, cx, cy, rx, ry,
    color + (alpha,)); the helper only makes the translucency explicit at
    each call site, so the muzzle, cheek and paw smears in draw_dog() read
    as sauce instead of as raw RGBA tuples.
    """
    blob(d, cx, cy, rx, ry, color + (alpha,))


def leaf(d, cx, cy, length, width, angle_deg, fill, outline=OUTLINE):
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


# ---- scene -----------------------------------------------------------------
def draw_background(img):
    d = ImageDraw.Draw(img)
    for y in range(0, sc(700)):
        t = y / sc(700)
        d.line([(0, y), (sc(W), y)], fill=lerp(WALL_TOP, WALL_BOT, t))
    # warm glow upper right (lamp light over the dog)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([sc(600), sc(-280), sc(1300), sc(420)],
               fill=(255, 214, 140, 50))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(90))))
    # wooden floor
    d = ImageDraw.Draw(img)
    d.rectangle([0, sc(700), sc(W), sc(H)], fill=WOOD)
    for y in (782, 864, 946):
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=WOOD_LINE, width=sc(3))
    for x in (300, 640, 930):
        d.line([(sc(x), sc(700)), (sc(x), sc(H))], fill=WOOD_DARK,
               width=sc(2))
    for (x0, y0, x1, y1) in [(60, 730, 260, 742), (700, 900, 900, 912),
                             (420, 980, 620, 992), (120, 830, 280, 820),
                             (760, 760, 950, 772)]:
        arc(d, (x0, y0 - 26, x1, y1 + 26), 200, 340, 2, fill=WOOD_DARK)
    # skirting board
    d.rectangle([0, sc(688), sc(W), sc(704)], fill=(232, 218, 192))
    d.line([(0, sc(688)), (sc(W), sc(688))], fill=OUTLINE, width=sc(2))


def draw_fairy_lights(img):
    d = ImageDraw.Draw(img)
    # two swags of lights across the top
    for (x0, x1, sag) in [(0, 512, 70), (512, 1024, 70)]:
        pts = []
        for i in range(33):
            t = i / 32.0
            x = x0 + (x1 - x0) * t
            y = 26 + sag * 4 * t * (1 - t)
            pts.append((x, y))
        line(d, pts, 3, fill=(90, 60, 30))
        colors = [(255, 90, 90), (255, 200, 80), (120, 220, 120),
                  (120, 180, 255), (255, 150, 220)]
        for i, (x, y) in enumerate(pts):
            if i % 3 == 0:
                c = colors[(i // 3) % len(colors)]
                ell(d, (x - 8, y + 2, x + 8, y + 18), fill=c,
                    outline=OUTLINE)
    # soft glow on the bulbs
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for (x0, x1, sag) in [(0, 512, 70), (512, 1024, 70)]:
        for i in range(33):
            t = i / 32.0
            x = x0 + (x1 - x0) * t
            y = 26 + sag * 4 * t * (1 - t)
            if i % 3 == 0:
                od.ellipse([sc(x - 16), sc(y - 4), sc(x + 16), sc(y + 24)],
                           fill=(255, 220, 130, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(sc(8))))


def draw_tree(img):
    d = ImageDraw.Draw(img)
    # Christmas tree, far left, behind the table
    cx = 130
    # trunk
    d.rectangle([sc(cx - 16), sc(560), sc(cx + 16), sc(640)], fill=(110, 70, 40))
    for (y0, y1, half) in [(210, 330, 92), (300, 430, 122), (400, 530, 152),
                           (500, 620, 178)]:
        poly(d, [(cx - half, y1), (cx, y0), (cx + half, y1)], fill=TREE,
             outline=TREE_DARK)
        poly(d, [(cx - half * 0.55, y1 - 18), (cx, y0 + 26),
                 (cx + half * 0.55, y1 - 18)], fill=TREE_LIGHT)
    # star
    sx, sy = cx, 188
    star = []
    for i in range(10):
        r = 26 if i % 2 == 0 else 11
        a = math.radians(-90 + i * 36)
        star.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    poly(d, star, fill=GOLD, outline=OUTLINE)
    # ornaments
    for (x, y, r, c) in [(86, 300, 13, BERRY), (180, 330, 12, GOLD),
                         (70, 420, 13, GOLD), (150, 450, 12, BERRY),
                         (200, 480, 13, (90, 140, 220)),
                         (96, 540, 12, (90, 140, 220)),
                         (170, 560, 13, GOLD), (120, 380, 11, (240, 120, 200))]:
        ell(d, (x - r, y - r, x + r, y + r), fill=c, outline=OUTLINE)
        ell(d, (x - r + 3, y - r + 3, x - r + 9, y - r + 9),
            fill=(255, 255, 255))
    # tinsel swags
    for (y0, y1) in [(330, 350), (450, 470), (560, 580)]:
        pts = []
        for i in range(17):
            t = i / 16.0
            x = cx - 120 + 240 * t
            y = y0 + 22 * math.sin(math.pi * t) + (y1 - y0) * t * 0.2
            pts.append((x, y))
        line(d, pts, 4, fill=GOLD)
    # presents at the base (one torn open)
    rrect(d, (18, 620, 92, 684), 6, fill=BERRY, outline=OUTLINE, width=sc(3))
    line(d, [(55, 620), (55, 684)], 5, fill=GOLD)
    line(d, [(18, 652), (92, 652)], 5, fill=GOLD)
    rrect(d, (150, 636, 228, 690), 6, fill=(90, 140, 220), outline=OUTLINE,
          width=sc(3))
    line(d, [(189, 636), (189, 690)], 5, fill=GOLD)
    # torn wrapping paper beside the presents
    poly(d, [(96, 676), (150, 668), (146, 690), (104, 694)], fill=(240, 120, 200),
         outline=OUTLINE)


def draw_table(img):
    d = ImageDraw.Draw(img)
    # dining table, left-centre, its right side collapsed: top tilts down
    # tabletop: thick slab, tilted (left edge high, right edge low)
    poly(d, [(30, 528), (472, 556), (472, 612), (30, 584)], fill=(122, 78, 40),
         outline=OUTLINE)
    poly(d, [(30, 528), (472, 556), (472, 572), (30, 544)], fill=(158, 106, 58))
    line(d, [(30, 584), (472, 612)], 3, fill=OUTLINE)
    # a stack of plates on the high end, a bowl sliding off the low end
    rim = rot_ellipse_pts(120, 540, 40, 11, -3)
    poly(d, rim, fill=WHITE, outline=OUTLINE)
    rim = rot_ellipse_pts(120, 534, 34, 9, -3)
    poly(d, rim, fill=(220, 220, 215), outline=OUTLINE)
    # legs: left leg standing, right leg folded under the collapsed side
    d.rectangle([sc(58), sc(572), sc(80), sc(700)], fill=(100, 62, 32),
                outline=OUTLINE)
    poly(d, [(428, 596), (452, 598), (492, 696), (466, 698)], fill=(100, 62, 32),
         outline=OUTLINE)
    # a plate sliding off the tilted top
    rim = rot_ellipse_pts(330, 566, 46, 12, 4)
    poly(d, rim, fill=WHITE, outline=OUTLINE)
    inner = rot_ellipse_pts(330, 566, 32, 8, 4)
    poly(d, inner, fill=(220, 220, 215))
    # fallen candlestick on the table edge
    line(d, [(400, 556), (448, 570)], 8, fill=GOLD)
    ell(d, (446, 564, 460, 578), fill=(255, 230, 140), outline=OUTLINE)
    # tipped wine bottle on the table
    line(d, [(180, 548), (232, 540)], 12, fill=(40, 90, 40))
    ell(d, (232, 534, 244, 548), fill=(40, 90, 40), outline=OUTLINE)

def draw_mess(img):
    d = ImageDraw.Draw(img)
    # gravy puddle under the turkey: lighter gold so it reads on the floor
    blob(d, 300, 806, 200, 48, (196, 142, 74), outline=(150, 104, 44))
    blob(d, 330, 800, 140, 30, (216, 164, 92))
    blob(d, 290, 818, 90, 20, (150, 104, 44))
    blob(d, 380, 790, 60, 14, (232, 186, 112))
    # the roast turkey, on its side on the floor, platter flipped beside it
    # platter (upside down)
    rim = rot_ellipse_pts(180, 742, 86, 20, -8)
    poly(d, rim, fill=(210, 210, 205), outline=OUTLINE)
    inner = rot_ellipse_pts(180, 742, 62, 13, -8)
    poly(d, inner, fill=(180, 180, 175))
    # turkey body: plump, rounded, wider at the breast
    ell(d, (216, 690, 470, 836), fill=TURKEY, outline=OUTLINE, width=sc(5))
    ell(d, (240, 706, 448, 806), fill=TURKEY_LIGHT)
    ell(d, (300, 720, 430, 790), fill=(222, 164, 104))
    # crispy skin stripes
    for (x0, y0, x1, y1) in [(280, 730, 330, 790), (330, 720, 380, 800),
                             (380, 722, 420, 786), (300, 800, 350, 820)]:
        line(d, [(x0, y0), (x1, y1)], 5, fill=TURKEY_DARK)
    # drumsticks sticking UP out of the bird against the wall, so the meat
    # and the white bone knobs both read clearly
    line(d, [(300, 706), (238, 642)], 18, fill=TURKEY)
    ell(d, (224, 626, 256, 658), fill=FUR_PALE, outline=OUTLINE)
    ell(d, (232, 634, 248, 650), fill=FUR_PALE, outline=OUTLINE)
    line(d, [(392, 702), (452, 640)], 18, fill=TURKEY)
    ell(d, (442, 624, 474, 656), fill=FUR_PALE, outline=OUTLINE)
    ell(d, (450, 632, 466, 648), fill=FUR_PALE, outline=OUTLINE)
    # a drumstick already pulled off and gnawed, lying by the turkey
    line(d, [(452, 800), (512, 828)], 16, fill=TURKEY)
    ell(d, (504, 816, 532, 844), fill=FUR_PALE, outline=OUTLINE)
    # the gnawed bone: bare, at the dog's side of the mess
    line(d, [(520, 872), (586, 902)], 10, fill=FUR_PALE)
    ell(d, (516, 862, 540, 886), fill=FUR_PALE, outline=OUTLINE)
    ell(d, (580, 892, 604, 916), fill=FUR_PALE, outline=OUTLINE)
    # cranberry sauce: bright red splats and a tipped bowl
    blob(d, 430, 700, 52, 20, SAUCE, outline=SAUCE_DARK)
    blob(d, 470, 726, 30, 12, SAUCE_LIGHT)
    blob(d, 150, 830, 60, 22, SAUCE, outline=SAUCE_DARK)
    blob(d, 520, 760, 34, 14, SAUCE, outline=SAUCE_DARK)
    blob(d, 240, 860, 44, 16, SAUCE, outline=SAUCE_DARK)
    # tipped sauce bowl
    rim = rot_ellipse_pts(120, 770, 40, 16, -20)
    poly(d, rim, fill=(60, 90, 160), outline=OUTLINE)
    # tipped wine glass + red wine puddle
    line(d, [(360, 850), (420, 880)], 6, fill=(220, 220, 215))
    ell(d, (414, 872, 440, 898), fill=(220, 220, 215), outline=OUTLINE)
    blob(d, 470, 896, 70, 18, WINE, outline=WINE)
    blob(d, 500, 892, 40, 10, (160, 40, 66))
    # torn Christmas crackers
    poly(d, [(80, 700), (150, 690), (158, 712), (88, 722)], fill=(240, 90, 90),
         outline=OUTLINE)
    poly(d, [(150, 690), (168, 694), (160, 714), (146, 710)], fill=(250, 200, 80),
         outline=OUTLINE)
    poly(d, [(520, 820), (580, 806), (590, 826), (530, 840)], fill=(90, 160, 90),
         outline=OUTLINE)
    # paper crown from a cracker, on the floor
    poly(d, [(200, 700), (220, 676), (240, 700), (260, 676), (280, 700),
             (260, 716), (220, 716)], fill=GOLD, outline=OUTLINE)
    # tinsel dragged across the floor
    pts = []
    for i in range(25):
        t = i / 24.0
        x = 60 + 560 * t
        y = 880 + 26 * math.sin(t * math.pi * 2.2)
        pts.append((x, y))
    line(d, pts, 5, fill=(200, 60, 90))
    pts2 = []
    for i in range(21):
        t = i / 20.0
        x = 120 + 420 * t
        y = 930 + 20 * math.sin(t * math.pi * 1.8 + 1.0)
        pts2.append((x, y))
    line(d, pts2, 5, fill=GOLD)
    # scattered sprouts / peas
    for (x, y) in [(560, 700), (590, 720), (540, 740), (610, 770),
                   (180, 880), (210, 900), (640, 840)]:
        ell(d, (x - 7, y - 7, x + 7, y + 7), fill=(90, 150, 70),
            outline=OUTLINE)


def draw_pawprints(img):
    d = ImageDraw.Draw(img)
    # red paw prints leading from the mess to the dog
    for (x, y, s) in [(560, 900, 1.0), (610, 876, 0.9), (656, 852, 0.8)]:
        r = 10 * s
        ell(d, (x - r, y - r * 0.8, x + r, y + r * 0.8), fill=SAUCE,
            outline=SAUCE_DARK)
        for (dx, dy) in [(-9, -11), (0, -14), (9, -11)]:
            tr = 3.6 * s
            ell(d, (x + dx * s - tr, y + dy * s - tr,
                    x + dx * s + tr, y + dy * s + tr), fill=SAUCE,
                outline=SAUCE_DARK)


def draw_dog(img):
    d = ImageDraw.Draw(img)
    # ground shadow
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    ell(od, (580, 884, 980, 924), fill=(40, 20, 8, 70))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(sc(10))))
    d = ImageDraw.Draw(img)
    # tucked tail, tip on the floor at the dog's left side
    arc(d, (560, 640, 700, 900), 100, 260, 40, fill=OUTLINE)
    arc(d, (560, 640, 700, 900), 100, 260, 32, fill=FUR_DARK)
    # seated body: big upright dome
    ell(d, (560, 540, 970, 900), fill=FUR, outline=OUTLINE, width=sc(5))
    # cream chest
    ell(d, (650, 660, 880, 900), fill=FUR_LIGHT)
    # back haunch shading
    arc(d, (560, 700, 740, 900), 90, 200, 10, fill=FUR_DARK)
    # floppy ears, hanging low and splayed outward (ears-back guilty look):
    # elongated rounded flaps just outside the head's silhouette, drawn
    # before the head so the head covers their inner half
    for (ecx, ang) in [(578, 10), (982, -10)]:
        poly(d, rot_ellipse_pts(ecx, 430, 40, 102, ang), fill=EAR,
             outline=OUTLINE)
        poly(d, rot_ellipse_pts(ecx, 440, 24, 78, ang), fill=FUR_DARK)
    # head
    ell(d, (596, 250, 962, 560), fill=FUR, outline=OUTLINE, width=sc(5))
    # forehead shading
    ell(d, (660, 262, 900, 330), fill=FUR_LIGHT)
    # raised worried brows
    arc(d, (646, 330, 742, 372), 200, 340, 6, fill=OUTLINE)
    arc(d, (816, 330, 912, 372), 200, 340, 6, fill=OUTLINE)
    # WIDE innocent eyes, pupils small and glancing up-left (shifty)
    for cx in (700, 858):
        ell(d, (cx - 52, 376, cx + 52, 480), fill=WHITE, outline=OUTLINE,
            width=sc(4))
        ell(d, (cx - 46, 382, cx + 46, 474), fill=EYE_BROWN,
            outline=(60, 38, 16), width=sc(3))
        # pupils shifted up-left: the "who, me?" glance
        ell(d, (cx - 32, 392, cx - 2, 430), fill=(18, 12, 8))
        ell(d, (cx - 38, 388, cx - 22, 404), fill=WHITE)
    # nervous sweat drop at the temple
    poly(d, [(940, 330), (926, 366), (954, 366)], fill=(140, 200, 240),
         outline=OUTLINE)
    ell(d, (926, 352, 954, 380), fill=(140, 200, 240), outline=OUTLINE)
    # cream muzzle
    ell(d, (664, 452, 896, 556), fill=FUR_PALE)
    # big dark nose
    ell(d, (736, 448, 824, 496), fill=NOSE, outline=OUTLINE)
    ell(d, (752, 456, 772, 472), fill=(255, 255, 255))
    # nervous mouth: small uneven half-smile, one side lifted
    line(d, [(780, 512), (780, 528)], 4, fill=OUTLINE)
    arc(d, (742, 516, 800, 544), 10, 170, 4, fill=OUTLINE)
    arc(d, (780, 514, 830, 540), 190, 350, 4, fill=OUTLINE)
    # whisker dots
    for (x, y) in [(700, 500), (720, 520), (700, 534), (860, 500),
                   (840, 520), (860, 534)]:
        ell(d, (x - 3, y - 3, x + 3, y + 3), fill=(150, 110, 60))
    # ---- the evidence: cranberry sauce smeared messily over the muzzle ----
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # one irregular smear low on the chin, mostly on one side, so the
    # nervous little mouth stays visible above it
    sauce_blob(od, 726, 554, 46, 15, SAUCE)
    sauce_blob(od, 782, 560, 30, 12, SAUCE_LIGHT, 225)
    sauce_blob(od, 700, 546, 20, 10, SAUCE, 225)
    # a short drip running down the chin from the mouth's left corner
    od.rounded_rectangle([sc(700), sc(556), sc(711), sc(578)], radius=sc(5),
                         fill=SAUCE + (235,))
    ell(od, (697, 574, 714, 588), fill=SAUCE + (235,))
    # smear on the cheek, like it wiped its face with a paw
    sauce_blob(od, 668, 470, 26, 12, SAUCE, 220)
    sauce_blob(od, 700, 486, 16, 8, SAUCE_LIGHT, 210)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    # holly sprig stuck on the head between the ears
    leaf(d, 748, 252, 84, 34, -30, HOLLY)
    leaf(d, 806, 248, 84, 34, 30, HOLLY)
    leaf(d, 778, 238, 70, 30, -75, (72, 148, 72))
    for (x, y) in [(772, 258), (788, 250), (780, 268)]:
        ell(d, (x - 8, y - 8, x + 8, y + 8), fill=BERRY, outline=OUTLINE)
    # red collar with a bell
    arc(d, (660, 540, 900, 640), 20, 160, 22, fill=(178, 32, 44))
    arc(d, (660, 540, 900, 640), 20, 160, 16, fill=SAUCE)
    ell(d, (762, 606, 798, 642), fill=GOLD, outline=OUTLINE)
    line(d, [(780, 624), (780, 636)], 3, fill=OUTLINE)
    # ---- front paws: RED-PAWED, the giveaway ----
    # paw shape: rounded pad with three toe bumps on top, fur showing at
    # the top edge, sauce splattered over the lower two-thirds
    for (x0, x1) in [(636, 746), (796, 906)]:
        cx = (x0 + x1) // 2
        # toe bumps
        for dx in (-32, 0, 32):
            ell(d, (cx + dx - 20, 796, cx + dx + 20, 836), fill=FUR,
                outline=OUTLINE, width=sc(3))
        ell(d, (x0, 816, x1, 896), fill=FUR, outline=OUTLINE, width=sc(4))
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        sauce_blob(od, cx, 862, 52, 30, SAUCE)
        sauce_blob(od, cx - 28, 842, 22, 12, SAUCE, 220)
        sauce_blob(od, cx + 30, 846, 20, 11, SAUCE_LIGHT, 220)
        sauce_blob(od, cx, 830, 14, 8, SAUCE, 200)
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
        # toe lines through the fur above the sauce
        for dx in (-16, 16):
            line(d, [(cx + dx, 800), (cx + dx, 824)], 3, fill=FUR_DARK)


def draw_sign(img):
    d = ImageDraw.Draw(img)
    # small wooden sign at the bottom: IT WASN'T ME.
    rrect(d, (288, 936, 736, 1006), 10, fill=(232, 200, 150),
          outline=OUTLINE, width=sc(4))
    line(d, [(300, 950), (724, 950)], 2, fill=(180, 140, 90))
    line(d, [(300, 992), (724, 992)], 2, fill=(180, 140, 90))
    font = ImageFont.truetype(FONT_BOLD, sc(40))
    text = "IT WASN'T ME."
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    d.text((sc(512) - tw // 2, sc(971) - th // 2), text, font=font,
           fill=(74, 40, 20))
    # two nails
    for x in (312, 712):
        ell(d, (x - 6, 965, x + 6, 977), fill=(90, 60, 30),
            outline=OUTLINE)


def draw_vignette(img):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([sc(-140), sc(-140), sc(W + 140), sc(H + 140)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(sc(150)))
    black = Image.new("RGBA", img.size, (0, 0, 0, 64))
    clear = Image.new("RGBA", img.size, (0, 0, 0, 0))
    img.alpha_composite(Image.composite(clear, black, mask))


def main():
    img = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    draw_background(img)
    draw_tree(img)
    draw_table(img)
    draw_mess(img)
    draw_pawprints(img)
    draw_dog(img)
    draw_fairy_lights(img)
    draw_sign(img)
    draw_vignette(img)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    img.save(OUT, format="PNG")
    print("wrote %s (%d bytes)" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
