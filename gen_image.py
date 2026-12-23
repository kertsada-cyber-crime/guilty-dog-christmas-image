#!/usr/bin/env python3
"""Paint entry.png: a golden retriever sitting next to the Christmas
dinner it just wrecked, doing its very best to look innocent.

On the left the feast lies in ruins — the table has keeled over, the
roast turkey is on the floor in a pool of gravy, cranberry sauce is
splashed everywhere, a wine glass has tipped over, crackers are torn
open and tinsel trails across the boards, with the Christmas tree
standing behind it all. On the right sits the dog, bolt upright and
wide-eyed, ears pinned back, a sprig of holly stuck to its head, its
muzzle and BOTH front paws smeared bright red with cranberry sauce, a
gnawed drumstick bone by its paw, and a trail of red paw prints leading
from the wreckage straight to it. A little wooden sign at the bottom
reads: IT WASN'T ME.

Everything is drawn procedurally with PIL — no randomness, no clock, no
network — so the same script always produces the same pixels. The
picture is painted at 2x and shrunk with LANCZOS to 1024x1024.
Run:  python3 gen_image.py   (writes entry.png next to this file)

Shape helpers and the colour swatches live in drawkit.py, and three of
the smaller painters (fairy lights, paw trail, vignette) live in
scenekit.py, which this file imports; this file only composes the scene,
one painter per part of the picture, laid down back to front in run(),
so the finished picture never depends on which file a painter sits in.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from drawkit import (
    BERRY_TONE, CREAM_TONE, EAR_TONE, EYE_TONE, FUR_CREAM, FUR_MAIN,
    FUR_SHADOW, FUR_SOFT, GOLD_TONE, GRAVY_TONE, HEIGHT, HOLLY_TONE,
    NOSE_TONE, OUTLINE_TONE, PINK_TONE, SAUCE_BRIGHT, SAUCE_DEEP,
    SAUCE_MAIN, SCALE, TREE_DEEP, TREE_MAIN, TREE_SOFT, TURKEY_DEEP,
    TURKEY_MAIN, TURKEY_SOFT, WALL_LIGHT, WALL_SHADE, WHITE_TONE,
    WIDTH, WINE_TONE, WOOD_DEEP, WOOD_GRAIN, WOOD_MID, blend_color,
    curve, leaf_shape, oval, polygon_shape, rotated_oval_points,
    round_box, sauce_splat, scale_xy, splat, stroke,
)
from scenekit import paint_fairy_lights, paint_paw_trail, paint_vignette

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---- scene -----------------------------------------------------------------
def paint_room(img):
    pen = ImageDraw.Draw(img)
    for row in range(0, scale_xy(700)):
        blend = row / scale_xy(700)
        pen.line([(0, row), (scale_xy(WIDTH), row)],
                 fill=blend_color(WALL_LIGHT, WALL_SHADE, blend))
    # a warm glow in the upper right, like lamplight falling on the dog
    halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    halo_pen = ImageDraw.Draw(halo)
    halo_pen.ellipse([scale_xy(600), scale_xy(-280), scale_xy(1300), scale_xy(420)],
                     fill=(255, 214, 140, 50))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(scale_xy(90))))
    # the wooden floor
    pen = ImageDraw.Draw(img)
    pen.rectangle([0, scale_xy(700), scale_xy(WIDTH), scale_xy(HEIGHT)], fill=WOOD_MID)
    for row in (782, 864, 946):
        pen.line([(0, scale_xy(row)), (scale_xy(WIDTH), scale_xy(row))], fill=WOOD_GRAIN, width=scale_xy(3))
    for col in (300, 640, 930):
        pen.line([(scale_xy(col), scale_xy(700)), (scale_xy(col), scale_xy(HEIGHT))], fill=WOOD_DEEP,
                 width=scale_xy(2))
    for (ax, ay, bx, by) in [(60, 730, 260, 742), (700, 900, 900, 912),
                             (420, 980, 620, 992), (120, 830, 280, 820),
                             (760, 760, 950, 772)]:
        curve(pen, (ax, ay - 26, bx, by + 26), 200, 340, 2, fill=WOOD_DEEP)
    # the skirting board where wall meets floor
    pen.rectangle([0, scale_xy(688), scale_xy(WIDTH), scale_xy(704)], fill=(232, 218, 192))
    pen.line([(0, scale_xy(688)), (scale_xy(WIDTH), scale_xy(688))], fill=OUTLINE_TONE, width=scale_xy(2))


def paint_christmas_tree(img):
    pen = ImageDraw.Draw(img)
    # the Christmas tree, far left, standing behind the table
    trunk_x = 130
    # the trunk
    pen.rectangle([scale_xy(trunk_x - 16), scale_xy(560), scale_xy(trunk_x + 16), scale_xy(640)], fill=(110, 70, 40))
    for (top, bottom, spread) in [(210, 330, 92), (300, 430, 122), (400, 530, 152),
                                  (500, 620, 178)]:
        polygon_shape(pen, [(trunk_x - spread, bottom), (trunk_x, top), (trunk_x + spread, bottom)], fill=TREE_MAIN,
             outline=TREE_DEEP)
        polygon_shape(pen, [(trunk_x - spread * 0.55, bottom - 18), (trunk_x, top + 26),
                   (trunk_x + spread * 0.55, bottom - 18)], fill=TREE_SOFT)
    # the star on top
    star_x, star_y = trunk_x, 188
    points = []
    for i in range(10):
        r = 26 if i % 2 == 0 else 11
        a = math.radians(-90 + i * 36)
        points.append((star_x + r * math.cos(a), star_y + r * math.sin(a)))
    polygon_shape(pen, points, fill=GOLD_TONE, outline=OUTLINE_TONE)
    # the baubles
    for (ox, oy, rad, col) in [(86, 300, 13, BERRY_TONE), (180, 330, 12, GOLD_TONE),
                               (70, 420, 13, GOLD_TONE), (150, 450, 12, BERRY_TONE),
                               (200, 480, 13, (90, 140, 220)),
                               (96, 540, 12, (90, 140, 220)),
                               (170, 560, 13, GOLD_TONE), (120, 380, 11, (240, 120, 200))]:
        oval(pen, (ox - rad, oy - rad, ox + rad, oy + rad), fill=col, outline=OUTLINE_TONE)
        oval(pen, (ox - rad + 3, oy - rad + 3, ox - rad + 9, oy - rad + 9),
            fill=(255, 255, 255))
    # the tinsel swags
    for (top, bottom) in [(330, 350), (450, 470), (560, 580)]:
        swag = []
        for i in range(17):
            t = i / 16.0
            x = trunk_x - 120 + 240 * t
            y = top + 22 * math.sin(math.pi * t) + (bottom - top) * t * 0.2
            swag.append((x, y))
        stroke(pen, swag, 4, fill=GOLD_TONE)
    # presents at the base (one torn open)
    round_box(pen, (18, 620, 92, 684), 6, fill=BERRY_TONE, outline=OUTLINE_TONE, width=scale_xy(3))
    stroke(pen, [(55, 620), (55, 684)], 5, fill=GOLD_TONE)
    stroke(pen, [(18, 652), (92, 652)], 5, fill=GOLD_TONE)
    round_box(pen, (150, 636, 228, 690), 6, fill=(90, 140, 220), outline=OUTLINE_TONE,
          width=scale_xy(3))
    stroke(pen, [(189, 636), (189, 690)], 5, fill=GOLD_TONE)
    # torn wrapping paper lying beside the presents
    polygon_shape(pen, [(96, 676), (150, 668), (146, 690), (104, 694)], fill=(240, 120, 200),
         outline=OUTLINE_TONE)


def paint_toppled_table(img):
    pen = ImageDraw.Draw(img)
    # the dining table, left-centre, its right side collapsed: the top
    # tilts down toward the floor
    # the tabletop: a thick slab, tilted (left edge high, right edge low)
    polygon_shape(pen, [(30, 528), (472, 556), (472, 612), (30, 584)], fill=(122, 78, 40),
         outline=OUTLINE_TONE)
    polygon_shape(pen, [(30, 528), (472, 556), (472, 572), (30, 544)], fill=(158, 106, 58))
    stroke(pen, [(30, 584), (472, 612)], 3, fill=OUTLINE_TONE)
    # a stack of plates on the high end, a bowl sliding off the low end
    edge = rotated_oval_points(120, 540, 40, 11, -3)
    polygon_shape(pen, edge, fill=WHITE_TONE, outline=OUTLINE_TONE)
    edge = rotated_oval_points(120, 534, 34, 9, -3)
    polygon_shape(pen, edge, fill=(220, 220, 215), outline=OUTLINE_TONE)
    # the legs: the left leg standing, the right leg folded under the
    # collapsed side
    pen.rectangle([scale_xy(58), scale_xy(572), scale_xy(80), scale_xy(700)], fill=(100, 62, 32),
                  outline=OUTLINE_TONE)
    polygon_shape(pen, [(428, 596), (452, 598), (492, 696), (466, 698)], fill=(100, 62, 32),
         outline=OUTLINE_TONE)
    # a plate sliding off the tilted top
    edge = rotated_oval_points(330, 566, 46, 12, 4)
    polygon_shape(pen, edge, fill=WHITE_TONE, outline=OUTLINE_TONE)
    core = rotated_oval_points(330, 566, 32, 8, 4)
    polygon_shape(pen, core, fill=(220, 220, 215))
    # a fallen candlestick on the table edge
    stroke(pen, [(400, 556), (448, 570)], 8, fill=GOLD_TONE)
    oval(pen, (446, 564, 460, 578), fill=(255, 230, 140), outline=OUTLINE_TONE)
    # a tipped wine bottle on the table
    stroke(pen, [(180, 548), (232, 540)], 12, fill=(40, 90, 40))
    oval(pen, (232, 534, 244, 548), fill=(40, 90, 40), outline=OUTLINE_TONE)

def paint_dinner_wreckage(img):
    pen = ImageDraw.Draw(img)
    # the gravy puddle under the turkey: a lighter gold so it reads on
    # the floor
    splat(pen, 300, 806, 200, 48, (196, 142, 74), outline=(150, 104, 44))
    splat(pen, 330, 800, 140, 30, (216, 164, 92))
    splat(pen, 290, 818, 90, 20, (150, 104, 44))
    splat(pen, 380, 790, 60, 14, (232, 186, 112))
    # the roast turkey, on its side on the floor, platter flipped beside it
    # the platter (upside down)
    edge = rotated_oval_points(180, 742, 86, 20, -8)
    polygon_shape(pen, edge, fill=(210, 210, 205), outline=OUTLINE_TONE)
    core = rotated_oval_points(180, 742, 62, 13, -8)
    polygon_shape(pen, core, fill=(180, 180, 175))
    # the turkey body: plump, rounded, wider at the breast
    oval(pen, (216, 690, 470, 836), fill=TURKEY_MAIN, outline=OUTLINE_TONE, width=scale_xy(5))
    oval(pen, (240, 706, 448, 806), fill=TURKEY_SOFT)
    oval(pen, (300, 720, 430, 790), fill=(222, 164, 104))
    # the crispy skin stripes
    for (x0, y0, x1, y1) in [(280, 730, 330, 790), (330, 720, 380, 800),
                             (380, 722, 420, 786), (300, 800, 350, 820)]:
        stroke(pen, [(x0, y0), (x1, y1)], 5, fill=TURKEY_DEEP)
    # the drumsticks sticking UP out of the bird against the wall, so the
    # meat and the white bone knobs both read clearly
    stroke(pen, [(300, 706), (238, 642)], 18, fill=TURKEY_MAIN)
    oval(pen, (224, 626, 256, 658), fill=FUR_CREAM, outline=OUTLINE_TONE)
    oval(pen, (232, 634, 248, 650), fill=FUR_CREAM, outline=OUTLINE_TONE)
    stroke(pen, [(392, 702), (452, 640)], 18, fill=TURKEY_MAIN)
    oval(pen, (442, 624, 474, 656), fill=FUR_CREAM, outline=OUTLINE_TONE)
    oval(pen, (450, 632, 466, 648), fill=FUR_CREAM, outline=OUTLINE_TONE)
    # a drumstick already pulled off and gnawed, lying by the turkey
    stroke(pen, [(452, 800), (512, 828)], 16, fill=TURKEY_MAIN)
    oval(pen, (504, 816, 532, 844), fill=FUR_CREAM, outline=OUTLINE_TONE)
    # the gnawed bone: bare, at the dog's side of the mess
    stroke(pen, [(520, 872), (586, 902)], 10, fill=FUR_CREAM)
    oval(pen, (516, 862, 540, 886), fill=FUR_CREAM, outline=OUTLINE_TONE)
    oval(pen, (580, 892, 604, 916), fill=FUR_CREAM, outline=OUTLINE_TONE)
    # cranberry sauce: bright red splats and a tipped bowl
    splat(pen, 430, 700, 52, 20, SAUCE_MAIN, outline=SAUCE_DEEP)
    splat(pen, 470, 726, 30, 12, SAUCE_BRIGHT)
    splat(pen, 150, 830, 60, 22, SAUCE_MAIN, outline=SAUCE_DEEP)
    splat(pen, 520, 760, 34, 14, SAUCE_MAIN, outline=SAUCE_DEEP)
    splat(pen, 240, 860, 44, 16, SAUCE_MAIN, outline=SAUCE_DEEP)
    # the tipped sauce bowl
    edge = rotated_oval_points(120, 770, 40, 16, -20)
    polygon_shape(pen, edge, fill=(60, 90, 160), outline=OUTLINE_TONE)
    # the tipped wine glass and the red wine puddle
    stroke(pen, [(360, 850), (420, 880)], 6, fill=(220, 220, 215))
    oval(pen, (414, 872, 440, 898), fill=(220, 220, 215), outline=OUTLINE_TONE)
    splat(pen, 470, 896, 70, 18, WINE_TONE, outline=WINE_TONE)
    splat(pen, 500, 892, 40, 10, (160, 40, 66))
    # the torn Christmas crackers
    polygon_shape(pen, [(80, 700), (150, 690), (158, 712), (88, 722)], fill=(240, 90, 90),
         outline=OUTLINE_TONE)
    polygon_shape(pen, [(150, 690), (168, 694), (160, 714), (146, 710)], fill=(250, 200, 80),
         outline=OUTLINE_TONE)
    polygon_shape(pen, [(520, 820), (580, 806), (590, 826), (530, 840)], fill=(90, 160, 90),
         outline=OUTLINE_TONE)
    # the paper crown from a cracker, on the floor
    polygon_shape(pen, [(200, 700), (220, 676), (240, 700), (260, 676), (280, 700),
               (260, 716), (220, 716)], fill=GOLD_TONE, outline=OUTLINE_TONE)
    # the tinsel dragged across the floor
    trail = []
    for i in range(25):
        t = i / 24.0
        x = 60 + 560 * t
        y = 880 + 26 * math.sin(t * math.pi * 2.2)
        trail.append((x, y))
    stroke(pen, trail, 5, fill=(200, 60, 90))
    trail2 = []
    for i in range(21):
        t = i / 20.0
        x = 120 + 420 * t
        y = 930 + 20 * math.sin(t * math.pi * 1.8 + 1.0)
        trail2.append((x, y))
    stroke(pen, trail2, 5, fill=GOLD_TONE)
    # the scattered sprouts and peas
    for (px, py) in [(560, 700), (590, 720), (540, 740), (610, 770),
                     (180, 880), (210, 900), (640, 840)]:
        oval(pen, (px - 7, py - 7, px + 7, py + 7), fill=(90, 150, 70),
            outline=OUTLINE_TONE)


def paint_guilty_dog(img):
    pen = ImageDraw.Draw(img)
    # the ground shadow
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer_pen = ImageDraw.Draw(layer)
    oval(layer_pen, (580, 884, 980, 924), fill=(40, 20, 8, 70))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(scale_xy(10))))
    pen = ImageDraw.Draw(img)
    # the tucked tail, tip resting on the floor at the dog's left side
    curve(pen, (560, 640, 700, 900), 100, 260, 40, fill=OUTLINE_TONE)
    curve(pen, (560, 640, 700, 900), 100, 260, 32, fill=FUR_SHADOW)
    # the seated body: a big upright dome
    oval(pen, (560, 540, 970, 900), fill=FUR_MAIN, outline=OUTLINE_TONE, width=scale_xy(5))
    # the cream chest
    oval(pen, (650, 660, 880, 900), fill=FUR_SOFT)
    # the back haunch shading
    curve(pen, (560, 700, 740, 900), 90, 200, 10, fill=FUR_SHADOW)
    # the floppy ears, hanging low and splayed outward (the ears-back
    # guilty look): elongated rounded flaps just outside the head's
    # silhouette, drawn before the head so the head covers their inner half
    for (ear_x, tilt) in [(578, 10), (982, -10)]:
        polygon_shape(pen, rotated_oval_points(ear_x, 430, 40, 102, tilt), fill=EAR_TONE,
             outline=OUTLINE_TONE)
        polygon_shape(pen, rotated_oval_points(ear_x, 440, 24, 78, tilt), fill=FUR_SHADOW)
    # the head
    oval(pen, (596, 250, 962, 560), fill=FUR_MAIN, outline=OUTLINE_TONE, width=scale_xy(5))
    # the forehead shading
    oval(pen, (660, 262, 900, 330), fill=FUR_SOFT)
    # the raised worried brows
    curve(pen, (646, 330, 742, 372), 200, 340, 6, fill=OUTLINE_TONE)
    curve(pen, (816, 330, 912, 372), 200, 340, 6, fill=OUTLINE_TONE)
    # the WIDE innocent eyes, pupils small and glancing up-left (shifty)
    for eye_x in (700, 858):
        oval(pen, (eye_x - 52, 376, eye_x + 52, 480), fill=WHITE_TONE, outline=OUTLINE_TONE,
            width=scale_xy(4))
        oval(pen, (eye_x - 46, 382, eye_x + 46, 474), fill=EYE_TONE,
            outline=(60, 38, 16), width=scale_xy(3))
        # pupils shifted up-left: the "who, me?" glance
        oval(pen, (eye_x - 32, 392, eye_x - 2, 430), fill=(18, 12, 8))
        oval(pen, (eye_x - 38, 388, eye_x - 22, 404), fill=WHITE_TONE)
    # the nervous sweat drop at the temple
    polygon_shape(pen, [(940, 330), (926, 366), (954, 366)], fill=(140, 200, 240),
         outline=OUTLINE_TONE)
    oval(pen, (926, 352, 954, 380), fill=(140, 200, 240), outline=OUTLINE_TONE)
    # the cream muzzle
    oval(pen, (664, 452, 896, 556), fill=FUR_CREAM)
    # the big dark nose
    oval(pen, (736, 448, 824, 496), fill=NOSE_TONE, outline=OUTLINE_TONE)
    oval(pen, (752, 456, 772, 472), fill=(255, 255, 255))
    # the nervous mouth: a small uneven half-smile, one side lifted
    stroke(pen, [(780, 512), (780, 528)], 4, fill=OUTLINE_TONE)
    curve(pen, (742, 516, 800, 544), 10, 170, 4, fill=OUTLINE_TONE)
    curve(pen, (780, 514, 830, 540), 190, 350, 4, fill=OUTLINE_TONE)
    # the whisker dots
    for (wx, wy) in [(700, 500), (720, 520), (700, 534), (860, 500),
                     (840, 520), (860, 534)]:
        oval(pen, (wx - 3, wy - 3, wx + 3, wy + 3), fill=(150, 110, 60))
    # ---- the evidence: cranberry sauce smeared messily over the muzzle ----
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer_pen = ImageDraw.Draw(layer)
    # one irregular smear low on the chin, mostly on one side, so the
    # nervous little mouth stays visible above it
    sauce_splat(layer_pen, 726, 554, 46, 15, SAUCE_MAIN)
    sauce_splat(layer_pen, 782, 560, 30, 12, SAUCE_BRIGHT, 225)
    sauce_splat(layer_pen, 700, 546, 20, 10, SAUCE_MAIN, 225)
    # a short drip running down the chin from the mouth's left corner
    layer_pen.rounded_rectangle([scale_xy(700), scale_xy(556), scale_xy(711), scale_xy(578)], radius=scale_xy(5),
                                fill=SAUCE_MAIN + (235,))
    oval(layer_pen, (697, 574, 714, 588), fill=SAUCE_MAIN + (235,))
    # a smear on the cheek, like it wiped its face with a paw
    sauce_splat(layer_pen, 668, 470, 26, 12, SAUCE_MAIN, 220)
    sauce_splat(layer_pen, 700, 486, 16, 8, SAUCE_BRIGHT, 210)
    img.alpha_composite(layer)
    pen = ImageDraw.Draw(img)
    # the holly sprig stuck on the head between the ears
    leaf_shape(pen, 748, 252, 84, 34, -30, HOLLY_TONE)
    leaf_shape(pen, 806, 248, 84, 34, 30, HOLLY_TONE)
    leaf_shape(pen, 778, 238, 70, 30, -75, (72, 148, 72))
    for (x, y) in [(772, 258), (788, 250), (780, 268)]:
        oval(pen, (x - 8, y - 8, x + 8, y + 8), fill=BERRY_TONE, outline=OUTLINE_TONE)
    # the red collar with a bell
    curve(pen, (660, 540, 900, 640), 20, 160, 22, fill=(178, 32, 44))
    curve(pen, (660, 540, 900, 640), 20, 160, 16, fill=SAUCE_MAIN)
    oval(pen, (762, 606, 798, 642), fill=GOLD_TONE, outline=OUTLINE_TONE)
    stroke(pen, [(780, 624), (780, 636)], 3, fill=OUTLINE_TONE)
    # ---- the front paws: RED-PAWED, the giveaway ----
    # the paw shape: a rounded pad with three toe bumps on top, fur
    # showing at the top edge, sauce splattered over the lower two-thirds
    for (left, right) in [(636, 746), (796, 906)]:
        mid = (left + right) // 2
        # the toe bumps
        for shift in (-32, 0, 32):
            oval(pen, (mid + shift - 20, 796, mid + shift + 20, 836), fill=FUR_MAIN,
                outline=OUTLINE_TONE, width=scale_xy(3))
        oval(pen, (left, 816, right, 896), fill=FUR_MAIN, outline=OUTLINE_TONE, width=scale_xy(4))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        layer_pen = ImageDraw.Draw(layer)
        sauce_splat(layer_pen, mid, 862, 52, 30, SAUCE_MAIN)
        sauce_splat(layer_pen, mid - 28, 842, 22, 12, SAUCE_MAIN, 220)
        sauce_splat(layer_pen, mid + 30, 846, 20, 11, SAUCE_BRIGHT, 220)
        sauce_splat(layer_pen, mid, 830, 14, 8, SAUCE_MAIN, 200)
        img.alpha_composite(layer)
        pen = ImageDraw.Draw(img)
        # the toe lines through the fur above the sauce
        for shift in (-16, 16):
            stroke(pen, [(mid + shift, 800), (mid + shift, 824)], 3, fill=FUR_SHADOW)


def paint_confession_sign(img):
    pen = ImageDraw.Draw(img)
    # the small wooden sign at the bottom: IT WASN'T ME.
    round_box(pen, (288, 936, 736, 1006), 10, fill=(232, 200, 150),
          outline=OUTLINE_TONE, width=scale_xy(4))
    stroke(pen, [(300, 950), (724, 950)], 2, fill=(180, 140, 90))
    stroke(pen, [(300, 992), (724, 992)], 2, fill=(180, 140, 90))
    face = ImageFont.truetype(FONT_BOLD, scale_xy(40))
    wording = "IT WASN'T ME."
    box = pen.textbbox((0, 0), wording, font=face)
    text_w = box[2] - box[0]
    text_h = box[3] - box[1]
    pen.text((scale_xy(512) - text_w // 2, scale_xy(971) - text_h // 2), wording, font=face,
             fill=(74, 40, 20))
    # the two nails
    for nail_x in (312, 712):
        oval(pen, (nail_x - 6, 965, nail_x + 6, 977), fill=(90, 60, 30),
            outline=OUTLINE_TONE)


def run():
    canvas = Image.new("RGBA", (scale_xy(WIDTH), scale_xy(HEIGHT)), (0, 0, 0, 0))
    paint_room(canvas)
    paint_christmas_tree(canvas)
    paint_toppled_table(canvas)
    paint_dinner_wreckage(canvas)
    paint_paw_trail(canvas)
    paint_guilty_dog(canvas)
    paint_fairy_lights(canvas)
    paint_confession_sign(canvas)
    paint_vignette(canvas)
    canvas = canvas.convert("RGB").resize((WIDTH, HEIGHT), Image.LANCZOS)
    canvas.save(OUT, format="PNG")
    print("wrote %s (%d bytes)" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    run()
