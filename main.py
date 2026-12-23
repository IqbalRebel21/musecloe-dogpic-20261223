#!/usr/bin/env python3
"""Caught Red-Pawed: a guilty dog beside a ruined Christmas dinner.
Pure PIL illustration, supersampled 2x then downscaled to 1024x1024.
Writes /output/entry.png (falls back to ./output/entry.png locally).
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
random.seed(1225)

def C(hexs):
    hexs = hexs.lstrip('#')
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

# palette
WALL   = C('f3dfba'); WALL2 = C('e8c99a'); FLOOR = C('8a5a33'); FLOOR2 = C('744a28')
GREEN  = C('1e5c3a'); GREEN2= C('2e7d4f'); GREEN3= C('17452c')
RED    = C('b3272d'); RED2  = C('d64541'); CREAM = C('fff6e3'); GOLD = C('e9b44c')
DOG    = C('e0a458'); DOG2  = C('c9853e'); DOG3  = C('f2c078'); DOGD = C('a96a2e')
INK    = C('3a2415'); SAUCE = C('8e3b1f'); TURK  = C('b06a2c'); TURK2= C('8a4f1e')
WHITE  = C('ffffff'); PINK  = C('e88a8a')

img = Image.new('RGB', (W, H), WALL)
d = ImageDraw.Draw(img, 'RGBA')

def P(x, y): return (x * S, y * S)
def box(x0, y0, x1, y1): return [x0*S, y0*S, x1*S, y1*S]
def ell(x0, y0, x1, y1, **kw): d.ellipse(box(x0, y0, x1, y1), **kw)
def rect(x0, y0, x1, y1, **kw): d.rectangle(box(x0, y0, x1, y1), **kw)
def rrect(x0, y0, x1, y1, r, **kw): d.rounded_rectangle(box(x0, y0, x1, y1), r*S, **kw)
def poly(pts, **kw): d.polygon([P(x, y) for x, y in pts], **kw)
def line(pts, fill, w=4, joint='curve'):
    d.line([P(x, y) for x, y in pts], fill=fill, width=max(1, int(w*S)), joint=joint)
def circ(cx, cy, r, **kw): ell(cx-r, cy-r, cx+r, cy+r, **kw)

def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        pts.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return pts

def blob(pts, fill, outline=None, w=3):
    """Smooth closed shape through control points (Catmull-Rom -> polygon)."""
    n = len(pts); out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1) % n], pts[(i+2) % n]
        for j in range(14):
            t = j / 14; t2, t3 = t*t, t*t*t
            out.append((0.5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3),
                        0.5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)))
    d.polygon([P(x, y) for x, y in out], fill=fill)
    if outline:
        d.line([P(x, y) for x, y in out] + [P(*out[0])], fill=outline,
               width=max(1, int(w*S)), joint='curve')
    return out

def shadow(cx, cy, rx, ry, alpha=70):
    pad = 26
    x0, y0 = max(0, int((cx-rx-pad)*S)), max(0, int((cy-ry-pad)*S))
    x1, y1 = min(W, int((cx+rx+pad)*S)), min(H, int((cy+ry+pad)*S))
    lay = Image.new('RGBA', (x1-x0, y1-y0), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([(cx-rx)*S-x0, (cy-ry)*S-y0,
                                 (cx+rx)*S-x0, (cy+ry)*S-y0], fill=(40, 20, 5, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(10*S))
    img.paste(Image.alpha_composite(img.crop((x0, y0, x1, y1)).convert('RGBA'),
              lay).convert('RGB'), (x0, y0))
    globals()['d'] = ImageDraw.Draw(img, 'RGBA')

def font(size):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                 '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size*S))
    try:
        return ImageFont.load_default(size=int(size*S))
    except TypeError:
        return ImageFont.load_default()

# ---------------------------------------------------------------- room
for y in range(0, 700, 4):                       # warm wall gradient
    t = y / 700
    rect(0, y, 1024, y+4, fill=tuple(int(WALL[i]+(WALL2[i]-WALL[i])*t) for i in range(3)))
rect(0, 690, 1024, 1024, fill=FLOOR)             # floor
for i in range(9):                               # floor boards
    y = 706 + i * 38
    line([(0, y), (1024, y - 14)], FLOOR2, 3)
for x in range(-200, 1200, 170):
    line([(x, 1024), (x + 90, 692)], FLOOR2, 3)
rect(0, 676, 1024, 694, fill=C('c9a06b'))        # skirting
# rug under the crime scene
ell(70, 800, 960, 1010, fill=C('7e2430'))
ell(105, 822, 925, 992, fill=C('93303c'))
ell(150, 845, 880, 968, fill=C('7e2430'))

# garland with lights across the top
for k in range(3):
    x0 = -40 + k * 380
    pts = bez((x0, 6), (x0+130, 92), (x0+250, 92), (x0+390, 2))
    line(pts, GREEN3, 13); line(pts, GREEN, 8)
    for j in range(1, 9):
        x, y = pts[j*4]
        col = [RED2, GOLD, C('7ec8e3'), C('f28bb4')][j % 4]
        circ(x, y+13, 15, fill=col + (70,))
        circ(x, y+13, 7, fill=col)
        circ(x-2, y+10, 2.4, fill=WHITE)
for x in (150, 512, 874):                       # bows
    poly([(x, 58), (x-34, 34), (x-30, 78)], fill=RED)
    poly([(x, 58), (x+34, 34), (x+30, 78)], fill=RED2)
    circ(x, 58, 9, fill=C('8e1f24'))

# framed picture, knocked crooked (more evidence of chaos)
def tilted_rect(cx, cy, w, h, ang, fill, outline=None, ow=4):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [(cx + (dx*ca - dy*sa), cy + (dx*sa + dy*ca))
           for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
    poly(pts, fill=fill)
    if outline:
        line(pts + [pts[0]], outline, ow)
    return pts
tilted_rect(838, 150, 196, 140, 11, C('6b4423'))
tilted_rect(838, 150, 168, 112, 11, C('bcd8e8'))
poly([(770, 196), (822, 128), (862, 172), (892, 140), (912, 196)], fill=C('eef6fb'))
circ(884, 122, 17, fill=GOLD)

# ---------------------------------------------------------------- tree (left)
shadow(118, 742, 105, 20, 60)
rect(96, 676, 142, 742, fill=C('6b4423'))
for i, (ty, tw) in enumerate([(470, 190), (368, 158), (272, 122), (182, 84)]):
    blob([(118-tw/2, ty+118), (118-tw/3, ty+52), (118, ty), (118+tw/3, ty+52),
          (118+tw/2, ty+118), (118+tw/4, ty+96), (118, ty+122), (118-tw/4, ty+96)],
         [GREEN, GREEN2, GREEN, GREEN2][i])
for _ in range(46):                              # ornaments + lights
    y = random.uniform(215, 575); half = 20 + (y-180) * 0.19
    x = 118 + random.uniform(-half, half)
    col = random.choice([RED2, GOLD, C('7ec8e3'), C('f28bb4'), WHITE])
    circ(x, y, random.uniform(5, 9), fill=col)
    circ(x-2, y-2, 2, fill=WHITE)
# star, knocked sideways by the commotion
sx, sy = 128, 158
star = []
for i in range(10):
    r = 34 if i % 2 == 0 else 15
    a = math.radians(-90 + 36*i + 24)
    star.append((sx + r*math.cos(a), sy + r*math.sin(a)))
poly(star, fill=GOLD, outline=C('b9822e'))
# presents, one already opened / chewed
rrect(28, 742, 118, 812, 6, fill=RED);  rect(66, 742, 80, 812, fill=GOLD)
rrect(24, 820, 104, 880, 6, fill=C('2e6da4')); rect(57, 820, 71, 880, fill=CREAM)

# ---------------------------------------------------------------- ruined dinner (right)
shadow(815, 792, 215, 30, 80)
# tipped-over chair on its side on the floor, legs pointing right
tilted_rect(896, 760, 24, 118, 12, C('7d5230'))
for ly in (722, 766, 810):
    line([(906, ly), (972, ly - 12)], C('6b4423'), 12)
    circ(974, ly - 12, 8, fill=C('54341a'))
# table legs (one splayed) + tilted top
line([(648, 590), (624, 792)], C('5d3a1e'), 22)
line([(912, 560), (934, 764)], C('5d3a1e'), 20)
line([(700, 596), (706, 770)], C('6b4423'), 16)
# tablecloth sliding off toward the dog
poly([(596, 512), (1006, 452), (1018, 532), (884, 556), (862, 606),
      (816, 566), (744, 600), (714, 558), (618, 588)], fill=C('f7ead2'),
     outline=C('d9c39c'))
poly([(596, 512), (1006, 452), (1012, 496), (606, 556)], fill=RED)   # runner
for x in range(640, 1000, 60):                   # cloth pattern dots
    circ(x, 548 - (x-640)*0.14, 5, fill=C('e5cfa8'))
# gravy boat tipped, sauce pouring off the edge
blob([(916, 466), (952, 440), (986, 456), (980, 490), (936, 498), (918, 488)],
     C('dfe9ee'), outline=C('9db4c0'), w=3)
blob([(948, 450), (980, 458), (968, 476), (942, 468)], SAUCE)
blob([(928, 500), (962, 492), (992, 506), (978, 526), (940, 524)], SAUCE)  # spill on cloth
# turkey platter, half-eaten: big bite taken out, one drumstick gone
ell(632, 478, 928, 572, fill=C('e8eef2'), outline=C('b9c9d4'))
ell(652, 488, 908, 560, fill=C('f4f8fa'))
blob([(678, 514), (700, 440), (782, 408), (864, 434), (894, 498),
      (848, 540), (736, 542), (688, 532)], TURK, outline=TURK2, w=4)
blob([(716, 484), (744, 438), (810, 428), (852, 460), (832, 498),
      (764, 508), (726, 500)], C('c47f3a'))      # roasted highlight
# one huge bite carved from the near side: scalloped pale exposed meat
blob([(702, 542), (714, 504), (748, 494), (772, 512), (800, 496),
      (832, 510), (844, 536), (806, 552), (740, 554)], C('f2d8ae'))
for bx, by in [(742, 526), (786, 532), (820, 524)]:
    circ(bx, by, 5, fill=C('d9b47e'))            # torn-meat speckles
line(bez((714, 510), (748, 494), (800, 494), (838, 522)), TURK2, 4)
# surviving drumstick, the other is just a bare bone on the cloth
line([(862, 462), (906, 424)], CREAM, 15)
blob([(834, 492), (846, 446), (884, 436), (898, 472), (872, 500)], TURK2)
circ(910, 420, 12, fill=CREAM); circ(922, 432, 11, fill=CREAM)
line([(640, 556), (692, 538)], CREAM, 11)        # picked-clean bone
circ(636, 552, 10, fill=CREAM); circ(640, 566, 10, fill=CREAM)
circ(696, 534, 10, fill=CREAM); circ(692, 548, 10, fill=CREAM)
# peas escaping across the cloth and floor
for px, py in [(700, 580), (742, 604), (788, 588), (828, 616),
               (724, 648), (792, 668), (700, 700)]:
    circ(px, py, 10, fill=C('58a447')); circ(px-3, py-3, 3, fill=C('9fd18a'))
# a side plate sliding off the near corner, fork following it
ell(596, 524, 690, 562, fill=C('e8eef2'), outline=C('b9c9d4'))
ell(616, 532, 670, 554, fill=C('f4f8fa'))
line([(626, 566), (600, 606)], C('b9c9d4'), 6)   # fork sliding off
for fx in range(4):
    line([(600+fx*7, 606), (594+fx*7, 624)], C('b9c9d4'), 4)
# spilled wine pooling under the table
ell(690, 846, 800, 880, fill=C('7e1f2e'))
ell(716, 854, 772, 870, fill=C('9c2b3e'))
# gravy paw prints: table -> dog (the smoking gun)
def pawprint(cx, cy, ang, col=SAUCE, s=1.0):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def rot(dx, dy): return (cx + (dx*ca - dy*sa)*s, cy + (dx*sa + dy*ca)*s)
    blob([rot(-17, 8), rot(-15, -10), rot(0, -18), rot(15, -10), rot(17, 8), rot(0, 17)], col)
    for dx, dy in [(-24, -16), (-8, -26), (9, -26), (24, -15)]:
        x, y = rot(dx, dy); circ(x, y, 7.5*s, fill=col)
pawprint(872, 730, -30); pawprint(786, 772, -18); pawprint(700, 806, -28)

# ---------------------------------------------------------------- THE DOG
shadow(438, 916, 265, 34, 85)
# tail wagging guiltily, motion arcs
blob([(242, 812), (162, 806), (116, 742), (142, 700), (208, 730), (254, 772)], DOG2)
blob([(148, 732), (120, 726), (134, 700), (170, 712)], CREAM)
# haunches + sitting body
blob([(268, 640), (300, 512), (420, 452), (548, 512), (592, 660),
      (578, 838), (500, 896), (356, 896), (282, 830)], DOG, outline=DOGD, w=4)
blob([(356, 896), (352, 700), (400, 580), (470, 580), (516, 712),
      (508, 896)], DOG3)                          # cream belly
blob([(268, 700), (330, 668), (372, 748), (352, 862), (282, 872), (250, 786)],
     DOG2, outline=DOGD, w=4)                     # left haunch
blob([(592, 700), (536, 668), (498, 752), (516, 862), (584, 870), (612, 786)],
     DOG2, outline=DOGD, w=4)                     # right haunch
# hind paws splayed, sauce on the toes
for px, flip in [(300, -1), (566, 1)]:
    blob([(px-58, 884), (px-52, 842), (px+8, 830), (px+56, 850), (px+58, 888),
          (px, 902)], DOG3, outline=DOGD, w=4)
    for tx in (-32, 0, 32):
        line([(px+tx, 856), (px+tx, 884)], DOGD, 4)
    circ(px + 30*flip, 862, 11, fill=SAUCE)
# standing front leg (centre) with gravy paw
blob([(398, 690), (446, 690), (450, 850), (442, 896), (402, 896), (394, 846)],
     DOG, outline=DOGD, w=4)
blob([(392, 896), (396, 856), (452, 856), (458, 896), (426, 908)], DOG3,
     outline=DOGD, w=4)
for tx in (408, 426, 444):
    line([(tx, 868), (tx, 892)], DOGD, 4)
circ(450, 880, 12, fill=SAUCE)
# hidden paw behind his back, clutching the stolen drumstick bone
blob([(560, 640), (632, 668), (656, 742), (618, 780), (566, 730)], DOG2,
     outline=DOGD, w=4)
line([(618, 742), (700, 700)], CREAM, 20)        # bone peeking out
circ(706, 694, 17, fill=CREAM); circ(714, 714, 16, fill=CREAM)
blob([(596, 716), (640, 700), (656, 742), (624, 772), (594, 752)], DOG3,
     outline=DOGD, w=4)                          # paw gripping it
for tx in (612, 630, 646):
    line([(tx, 716), (tx+4, 744)], DOGD, 4)
circ(648, 726, 11, fill=SAUCE)

# ---- head: huge, ears flat down, fake innocence turned up to eleven
blob([(252, 330), (268, 212), (372, 140), (500, 142), (592, 224),
      (598, 352), (528, 452), (424, 478), (322, 448)], DOG, outline=DOGD, w=5)
blob([(300, 190), (380, 148), (480, 156), (540, 220), (470, 252),
      (360, 250), (302, 228)], DOG3)             # forehead light
# droopy ears pressed flat
blob([(282, 196), (214, 236), (196, 360), (226, 470), (284, 486),
      (312, 392), (306, 268)], DOG2, outline=DOGD, w=4)
blob([(244, 272), (228, 380), (248, 452), (278, 440), (284, 340), (272, 272)],
     C('b57a36'))
blob([(572, 200), (636, 246), (648, 368), (614, 472), (558, 484),
      (534, 388), (542, 270)], DOG2, outline=DOGD, w=4)
blob([(600, 278), (614, 384), (594, 452), (566, 438), (560, 342), (574, 276)],
     C('b57a36'))
# muzzle
blob([(338, 392), (366, 322), (486, 322), (518, 392), (492, 460),
      (428, 478), (364, 456)], C('f6d9a8'), outline=DOGD, w=4)
# SAUCE all over the muzzle — the evidence he forgot
blob([(352, 424), (398, 398), (452, 404), (486, 432), (462, 466),
      (398, 470), (360, 452)], SAUCE)
blob([(400, 452), (422, 452), (424, 488), (412, 502), (400, 484)], SAUCE)  # drip
circ(352, 404, 13, fill=SAUCE); circ(500, 414, 11, fill=SAUCE)
circ(474, 380, 8, fill=SAUCE);  circ(372, 368, 7, fill=SAUCE)
for cx_, cy_, cr in [(330, 440, 6), (524, 446, 6), (452, 486, 5), (388, 492, 5)]:
    circ(cx_, cy_, cr, fill=C('d9a05a'))         # crumbs
# nose + wobbly forced-innocent smile under the sauce
blob([(392, 344), (428, 330), (464, 344), (458, 378), (428, 390), (398, 376)],
     INK)
ell(406, 340, 432, 354, fill=C('7a5c48'))         # nose shine
line([(428, 388), (428, 410)], INK, 5)
line(bez((428, 410), (404, 430), (380, 428), (366, 412)), INK, 6)
line(bez((428, 410), (452, 432), (480, 428), (492, 410)), INK, 6)
# tongue poking out sideways, also sauced
blob([(482, 420), (514, 424), (520, 464), (500, 486), (482, 462)], PINK,
     outline=C('c96a6a'), w=3)
line([(500, 434), (502, 468)], C('c96a6a'), 4)
circ(510, 456, 7, fill=SAUCE)
# EYES: enormous puppy eyes, pupils slid up-and-away (shifty)
for ex in (348, 508):
    ell(ex-52, 238, ex+52, 340, fill=WHITE, outline=INK)
    ell(ex-46, 246, ex+2, 314, fill=C('5a3a1e'))        # iris slid up-and-away
    ell(ex-38, 256, ex-8, 304, fill=INK)                # pupil
    circ(ex-32, 266, 10, fill=WHITE)                    # big highlight
    circ(ex-14, 292, 5, fill=WHITE)
    line(bez((ex-54, 262), (ex-20, 228), (ex+30, 228), (ex+54, 258)), INK, 7)
# eyebrows raised in the middle: peak guilty-innocent
line(bez((300, 222), (330, 192), (372, 188), (398, 208)), DOGD, 11)
line(bez((556, 222), (526, 192), (484, 188), (458, 208)), DOGD, 11)
# worried forehead wrinkles + blush
line(bez((386, 196), (410, 184), (446, 184), (470, 196)), C('c9853e'), 5)
ell(286, 352, 344, 392, fill=PINK + (110,))
ell(514, 352, 572, 392, fill=PINK + (110,))
# crooked Santa hat, pom-pom over one ear
blob([(330, 168), (420, 66), (540, 40), (596, 84), (548, 140),
      (430, 168), (356, 192)], RED, outline=C('8e1f24'), w=4)
blob([(318, 150), (430, 118), (560, 126), (574, 168), (452, 196),
      (340, 194)], CREAM, outline=C('d9c39c'), w=3)     # hat brim
circ(592, 92, 30, fill=CREAM, outline=C('d9c39c'))
circ(582, 82, 10, fill=WHITE)
# tinsel strand caught on his ear
line(bez((610, 300), (652, 360), (640, 430), (606, 478)), GOLD, 6)
for tx, ty in [(632, 348), (646, 398), (622, 448)]:
    circ(tx, ty, 7, fill=RED2)
# Christmas collar with a bell, half-hidden by the sauce drip
blob([(330, 478), (428, 512), (526, 478), (532, 512), (428, 548), (324, 512)],
     RED, outline=C('8e1f24'), w=3)
circ(428, 540, 20, fill=GOLD, outline=C('b9822e'))
line([(414, 548), (442, 548)], C('b9822e'), 4)
circ(428, 556, 5, fill=C('8a5f1e'))
# raised paw drawn last so it sits IN FRONT of the ear: "who, me?"
blob([(330, 630), (238, 578), (196, 486), (240, 452), (304, 522), (360, 592)],
     DOG, outline=DOGD, w=4)
blob([(156, 478), (162, 400), (218, 372), (262, 408), (254, 482), (204, 508)],
     DOG3, outline=DOGD, w=4)                     # raised paw pad facing us
ell(182, 436, 234, 484, fill=PINK)               # main pad
for tx, ty in [(176, 410), (206, 394), (236, 406)]:
    ell(tx-13, ty-16, tx+13, ty+16, fill=PINK)   # toe beans
circ(248, 466, 13, fill=SAUCE)                   # sauce on the "innocent" paw

# ---------------------------------------------------------------- caption
rrect(232, 922, 792, 992, 34, fill=GREEN3, outline=GOLD)
d.rounded_rectangle(box(232, 922, 792, 992), 34*S, outline=GOLD, width=4*S)
msg = "I found it like this."
f = font(46)
tw = d.textlength(msg, font=f)
d.text(((W - tw) / 2, 934*S), msg, font=f, fill=CREAM)

# ---------------------------------------------------------------- save
out = img.resize((1024, 1024), Image.LANCZOS)
os.makedirs('/output', exist_ok=True)
path = '/output/entry.png'
try:
    out.save(path, optimize=True)
except OSError:
    os.makedirs('output', exist_ok=True)
    path = 'output/entry.png'
    out.save(path, optimize=True)
print(path, out.size, os.path.getsize(path))
