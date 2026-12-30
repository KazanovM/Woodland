"""WOODLAND art v2 — blue izba, full-HD hi-bit redraw from scratch.
Canvas 1920x1080 RGBA (transparent outside the house). Coordinates match the
final 16:9 stage. No previous WOODLAND pixels are used.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.join(ROOT, 'art_v2', 'objects')
REVIEW = os.path.join(ROOT, 'art_v2', 'review')
os.makedirs(OUT, exist_ok=True); os.makedirs(REVIEW, exist_ok=True)
W, H = 1920, 1080
S = 2


def C(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def sc(pts):
    return [(int(round(x * S)), int(round(y * S))) for x, y in pts]


def box(b):
    return tuple(int(round(v * S)) for v in b)


def new_canvas():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def poly(im, pts, fill, outline=None, width=1):
    ImageDraw.Draw(im).polygon(sc(pts), fill=fill, outline=outline, width=max(1, int(round(width * S))))


def line(im, pts, fill, width=1, joint='curve'):
    ImageDraw.Draw(im).line(sc(pts), fill=fill, width=max(1, int(round(width * S))), joint=joint)


def ell(im, b, fill=None, outline=None, width=1):
    ImageDraw.Draw(im).ellipse(box(b), fill=fill, outline=outline, width=max(1, int(round(width * S))))


def rect(im, b, fill=None, outline=None, width=1):
    ImageDraw.Draw(im).rectangle(box(b), fill=fill, outline=outline, width=max(1, int(round(width * S))))


def poly_mask(pts):
    m = Image.new('L', (W * S, H * S), 0)
    ImageDraw.Draw(m).polygon(sc(pts), fill=255)
    return m


def sym(cx, half):
    return [(cx + x, y) for x, y in half] + [(cx - x, y) for x, y in reversed(half)]


# ------------------------------------------------------------------ palette
BLUE_EDGE = C('142e42')
BLUE_D = C('1c425a')
BLUE_M = C('2b6683')
BLUE_L = C('39829c')
BLUE_H = C('5ca3b7')
BLUE_HH = C('9bcbd1')
BLUE_SH = C('15364d')
CREAM_EDGE = C('41301f')
CREAM_D = C('8c7b56')
CREAM = C('c3b38a')
CREAM_L = C('e0d1a8')
CREAM_H = C('f5e8c1')
CREAM_HH = C('fff7dd')
ROOF_EDGE = C('24160e')
ROOF_D = C('4c2d16')
ROOF_M = C('72451f')
ROOF_L = C('996334')
ROOF_H = C('bf8a4d')
ROOF_HH = C('e1b97a')
STONE_D = C('343b32'); STONE = C('565d4d'); STONE_L = C('7d7e68'); STONE_H = C('a6a184')


def draw_roof(im):
    """Shingled triangular roof, seen frontally, with deep overhangs."""
    A = (1392, 104); L = (862, 464); R = (1916, 464)
    # texture over a wide rectangle; later clipped to the exact triangle + eave
    tex = new_canvas(); d = ImageDraw.Draw(tex)
    d.rectangle(box((820, 70, 1920, 500)), fill=ROOF_D)
    rnd = random.Random(2024)
    row = 0
    y = 100
    while y < 500:
        t = (y - A[1]) / (L[1] - A[1])
        half = (A[0] - L[0]) * max(0.0, t) + 26
        x = A[0] - half - (row % 2) * 11
        while x < A[0] + half:
            w = rnd.uniform(19, 25)
            # overlapping rows of hand-cut shingles: body + lower shadow/lip + top glint
            base = rnd.choice(['#6e4422', '#794b26', '#85542b', '#926032', '#8b592f', '#7c4d27',
                               '#a06c3c', '#74471f', '#996536'])
            poly(tex, [(x, y + 4), (x + 2, y), (x + w - 2, y + rnd.uniform(-1, 1)), (x + w, y + 5),
                       (x + w - 1, y + 18), (x + w - 4, y + 21), (x + w / 2, y + 23), (x + 3, y + 20),
                       (x, y + 16)], C(base))
            line(tex, [(x + 2, y + 3), (x + w - 3, y + 2)], C('#bb874d'), .8)
            line(tex, [(x + 3, y + 20), (x + w * .5, y + 22), (x + w - 3, y + 19)], C('#3f2513'), 1.2)
            if rnd.random() < .28:
                line(tex, [(x + w * .42, y + 5), (x + w * .48, y + 15)], C('#b18350'), .55)
            if rnd.random() < .18:
                ell(tex, (x + w * .25, y + 8, x + w * .35, y + 15), C('#d2a267', 120))
            x += w + 1.2
        y += 20
        row += 1
    # dark ridges along the inner shade bands
    for yy in range(108, 500, 60):
        t = max(0, (yy - A[1]) / (L[1] - A[1]))
        hw = (A[0] - L[0]) * t
        line(tex, [(A[0] - hw, yy), (A[0] + hw, yy)], C('5b361b', 70), 1.2)
    mask = poly_mask([A, R, L])
    tex.putalpha(ImageChops.multiply(tex.getchannel('A'), mask))
    im.alpha_composite(tex)

    # thick bottom eave (visible edge of the roof deck)
    rect(im, (857, 458, 1920, 480), ROOF_EDGE)
    rect(im, (865, 451, 1920, 467), C('#5d3b20'))
    rect(im, (869, 450, 1920, 457), C('#b17b44'))
    line(im, [(870, 459), (1920, 459)], C('#d5a163'), .8)
    for x in range(882, 1920, 34):
        rect(im, (x, 467, x + 13, 476), C('#3c2414'))
        rect(im, (x + 2, 465, x + 11, 469), C('#8d6138'))
    line(im, [(862, 464), (1916, 464)], ROOF_EDGE, 2.2)
    # outer roof silhouette lines and three weathered highlights
    line(im, [A, L], ROOF_EDGE, 2.4); line(im, [A, R], ROOF_EDGE, 2.4)
    line(im, [(A[0] - 7, A[1] + 14), (L[0] + 16, L[1] - 22)], C('#bd8a53'), 1.25)
    line(im, [(A[0] + 8, A[1] + 19), (R[0] - 18, R[1] - 22)], C('#c49258'), 1.0)
    # a few mossy/aged shingles along the lower left eave
    rnd = random.Random(71)
    for k in range(16):
        x = 915 + k * 13 + rnd.randint(-3, 3); y = 438 + rnd.randint(-2, 3)
        ell(im, (x, y, x + rnd.randint(5, 11), y + rnd.randint(2, 4)), C(rnd.choice(['#7a7650', '#59603e', '#8e7d50']), 180))
    # carved wooden finial above the ridge
    poly(im, [(1385, 100), (1392, 62), (1399, 100)], ROOF_EDGE)
    poly(im, [(1388, 92), (1392, 68), (1396, 92)], C('#875328'))
    ell(im, (1387, 76, 1397, 91), C('#c79855'))
    line(im, [(1392, 78), (1392, 90)], C('#513019'), .8)
    rect(im, (1383, 97, 1401, 112), C('#5c3a20'))
    line(im, [(1385, 98), (1400, 98)], C('#d6ac6e'), .8)


def draw_wall(im):
    # main body + gable texture generated on one image and clipped to union
    tex = new_canvas()
    # outside colours don't matter; wall is clipped later
    rect(tex, (960, 410, 1840, 900), BLUE_M)
    # lower wall: horizontal clapboards, each with a sunlit lip and a deep seam
    rnd = random.Random(3301)
    y = 438.0
    while y < 886:
        hgt = 24.0
        c0 = rnd.choice(['#2e6f8b', '#2b6885', '#317692', '#2c6d89', '#347994', '#2a6682'])
        rect(tex, (985, y, 1800, y + hgt), C(c0))
        line(tex, [(990, y + 1.3), (1798, y + 1.3)], C('#4a95ad'), 1.1)
        line(tex, [(990, y + hgt - 1), (1798, y + hgt - 1)], C('#17384f'), 1.8)
        # short grain marks and weather streaks
        for k in range(10):
            xx = rnd.uniform(1000, 1750); yy = y + rnd.uniform(5, 17)
            ln = rnd.uniform(8, 38)
            line(tex, [(xx, yy), (xx + ln, yy + rnd.uniform(-1.3, 1.3))], C(rnd.choice(['#3e819b', '#235a76'])), .6)
        # staggered board joints
        for k in range(4):
            xx = rnd.uniform(1030, 1750)
            line(tex, [(xx, y + 2), (xx, y + hgt - 2)], C('#1c425a'), .8)
        y += hgt
    # upper gable: vertical planks, brighter at the sunlit left side
    for x in range(990, 1810, 27):
        c0 = rnd.choice(['#2d6e8b', '#327692', '#2b6885', '#357c98'])
        rect(tex, (x, 180, x + 25, 450), C(c0))
        line(tex, [(x + 1, 220), (x + 1, 448)], C('#4d97af'), .9)
        line(tex, [(x + 25, 215), (x + 25, 448)], C('#183a50'), 1.4)
        for k in range(2):
            xx = x + rnd.uniform(6, 20); yy = rnd.uniform(250, 420); ll = rnd.uniform(8, 23)
            line(tex, [(xx, yy), (xx + rnd.uniform(-1, 1), yy + ll)], C('#3f829a'), .65)
    # diagonal grain marks on the lower wall
    for k in range(160):
        xx = rnd.uniform(1010, 1770); yy = rnd.uniform(450, 870)
        line(tex, [(xx, yy), (xx + rnd.uniform(2, 12), yy + rnd.uniform(-.5, .7))],
             C(rnd.choice(['#4387a0', '#245b76'])), .55)
    # light falloff: cool shade at right side and under the roof
    ov = new_canvas()
    # soft vertical bands are drawn opaque-ish; later alpha composite
    for i, (x0, x1, a) in enumerate([(1580, 1778, 28), (1660, 1778, 30), (1720, 1778, 22)]):
        poly(ov, [(x0, 445), (x1, 445), (x1, 884), (x0, 884)], (12, 27, 39, a))
    poly(ov, [(1006, 445), (1778, 445), (1778, 482), (1006, 482)], (8, 22, 30, 78))
    tex.alpha_composite(ov)
    # wall silhouette: gable triangle + rectangle
    m = Image.new('L', (W * S, H * S), 0)
    dm = ImageDraw.Draw(m)
    dm.polygon(sc([(1392, 196), (1790, 447), (994, 447)]), fill=255)
    dm.rectangle(box((1006, 444, 1778, 882)), fill=255)
    tex.putalpha(ImageChops.multiply(tex.getchannel('A'), m))
    im.alpha_composite(tex)
    # crisp silhouette outline
    line(im, [(1392, 196), (994, 447)], BLUE_EDGE, 2.4)
    line(im, [(1392, 196), (1790, 447)], BLUE_EDGE, 2.4)
    rect(im, (1006, 444, 1778, 882), None, BLUE_EDGE, 2.4)


def carved_band_path(im, pts, width=25, cut=True, holes=True):
    """Cream carved bargeboard following a line. A dark underlay, warm face,
    bright arris and a row of pierced lozenges give it the izba look."""
    line(im, [(x + 1.5, y + 4.0) for x, y in pts], (26, 24, 20, 190), width + 7)
    line(im, pts, CREAM_EDGE, width + 3)
    line(im, pts, CREAM, width)
    line(im, [(x - width * .16, y - width * .10) for x, y in pts], CREAM_H, max(1.0, width * .20))
    if holes:
        # sample along the line and alternate carved diamond windows
        segs = list(zip(pts[:-1], pts[1:]))
        tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
        step = max(17.0, width * 1.25)
        n = max(2, int(tot / step))
        for i in range(1, n, 2):
            d = i * tot / (n + 1)
            acc = 0
            for a, b in segs:
                le = math.hypot(b[0] - a[0], b[1] - a[1])
                if acc + le >= d:
                    t = (d - acc) / max(le, 1e-6)
                    x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
                    r = width * .29
                    poly(im, [(x - r, y), (x, y - r * 1.25), (x + r, y), (x, y + r * 1.15)], BLUE_SH)
                    line(im, [(x - r * .55, y - r * .2), (x, y - r * .75)], CREAM_HH, .7)
                    ell(im, (x - r * .25, y - r * .1, x + r * .25, y + r * .45), CREAM_D)
                    break
                acc += le


def draw_bargeboards(im):
    # two cream lace boards just inside the roof edge
    carved_band_path(im, [(1392, 199), (1000, 445)], width=28)
    carved_band_path(im, [(1392, 199), (1784, 445)], width=28)
    # little painted ridge bow at the peak
    ell(im, (1377, 182, 1407, 212), CREAM_EDGE)
    ell(im, (1381, 186, 1403, 208), CREAM)
    ell(im, (1386, 190, 1398, 202), BLUE_M)
    # frieze line below gable base
    rect(im, (1004, 432, 1780, 447), C('#1b4056'))
    rect(im, (1004, 436, 1780, 443), C('#2b6683'))
    for x in range(1020, 1775, 27):
        poly(im, [(x, 436), (x + 7, 440), (x + 14, 436), (x + 7, 447)], CREAM_D)
        poly(im, [(x + 2, 438), (x + 7, 441), (x + 12, 438), (x + 7, 444)], CREAM_L)


def draw_corner_board(im, x0, y0, y1, w=46):
    rect(im, (x0, y0, x0 + w, y1), BLUE_D, BLUE_EDGE, 1.8)
    rect(im, (x0 + 3, y0 + 2, x0 + w - 3, y1 - 3), C('#2e6d89'))
    rect(im, (x0 + 8, y0 + 6, x0 + w - 9, y1 - 9), None, C('#4a95ad'), 1.0)
    # repeated folk whorls down the board
    cy = y0 + 42
    while cy < y1 - 18:
        ell(im, (x0 + 14, cy - 9, x0 + w - 14, cy + 9), CREAM_D, CREAM_EDGE, 1)
        ell(im, (x0 + 18, cy - 5, x0 + w - 18, cy + 5), CREAM_L)
        ell(im, (x0 + w / 2 - 2.5, cy - 2.5, x0 + w / 2 + 2.5, cy + 2.5), BLUE_D)
        poly(im, [(x0 + w / 2, cy - 13), (x0 + w / 2 + 4, cy - 9), (x0 + w / 2, cy - 5), (x0 + w / 2 - 4, cy - 9)], CREAM_D)
        line(im, [(x0 + 8, cy + 15), (x0 + w - 8, cy + 15)], C('#1c435c'), 1.0)
        cy += 54


def draw_glass(im, x0, y0, x1, y1, cols=2, rows=3, warm=False):
    rect(im, (x0, y0, x1, y1), C('#0c2029'))
    fw = 5.0
    pw = ((x1 - x0) - fw * (cols + 1)) / cols
    ph = ((y1 - y0) - fw * (rows + 1)) / rows
    for rr in range(rows):
        for cc in range(cols):
            px0 = x0 + fw + cc * (pw + fw); py0 = y0 + fw + rr * (ph + fw)
            rect(im, (px0, py0, px0 + pw, py0 + ph), C('#173c4a'))
            # upper-left cool sky reflection
            poly(im, [(px0 + 1, py0 + 1), (px0 + pw - 1, py0 + 1), (px0 + pw * .32, py0 + ph * .46), (px0 + 1, py0 + ph * .58)], C('#2e6577'))
            poly(im, [(px0 + 2, py0 + 2), (px0 + pw * .42, py0 + 2), (px0 + 3, py0 + ph * .33)], C('#4b8f9d'))
            line(im, [(px0 + pw * .52, py0 + 5), (px0 + pw * .56, py0 + 17)], C('#8bc4ca'), .8)
            line(im, [(px0 + pw * .65, py0 + 7), (px0 + pw * .68, py0 + 13)], C('#69a8b6'), .7)
            if warm:
                ell(im, (px0 + pw * .48, py0 + ph * .60, px0 + pw * .92, py0 + ph * .88), C('#8d6b3d', 180))
            # dark lower corner
            poly(im, [(px0 + 1, py0 + ph - 1), (px0 + pw * .45, py0 + ph - 1), (px0 + 1, py0 + ph * .68)], C('#0b222d'))
            rect(im, (px0, py0, px0 + pw, py0 + ph), None, C('#08171e'), 1.1)
    # wooden/cream mullions
    for cc in range(cols + 1):
        xx = x0 + cc * (pw + fw)
        rect(im, (xx, y0 + 1, xx + fw, y1 - 1), CREAM_D)
        line(im, [(xx + 1.2, y0 + 2), (xx + 1.2, y1 - 2)], CREAM_H, .85)
        line(im, [(xx + fw - 1, y0 + 2), (xx + fw - 1, y1 - 2)], CREAM_EDGE, .8)
    for rr in range(rows + 1):
        yy = y0 + rr * (ph + fw)
        rect(im, (x0 + 1, yy, x1 - 1, yy + fw), CREAM_D)
        line(im, [(x0 + 2, yy + 1.1), (x1 - 2, yy + 1.1)], CREAM_H, .7)
        line(im, [(x0 + 2, yy + fw - 1), (x1 - 2, yy + fw - 1)], CREAM_EDGE, .75)
    # glass reflection slashes across the mullions
    for k in range(3):
        sx = x0 + 12 + k * ((x1 - x0 - 24) / 2)
        line(im, [(sx, y0 + 16), (sx + 15, y0 + 4)], C('#a8d2cf', 85), .55)
    # frame itself (hollow outlines — never paint over the panes here)
    rect(im, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), None, CREAM_EDGE, 2.4)
    rect(im, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), None, CREAM_D, 1.8)
    rect(im, (x0 - 1, y0 - 1, x1 + 1, y1 + 1), None, CREAM_L, 1.2)
    line(im, [(x0 + 1, y0 - 0.3), (x1 - 1, y0 - 0.3)], CREAM_HH, .75)


def draw_shutter_panel(im, x0, y0, x1, y1, flipped=False):
    rect(im, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), CREAM_EDGE)
    rect(im, (x0, y0, x1, y1), CREAM_D)
    rect(im, (x0 + 2, y0 + 2, x1 - 2, y1 - 2), CREAM_L)
    # highlighted outer rim
    line(im, [(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], CREAM_HH, .8)
    line(im, [(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], CREAM_H, .65)
    # two recessed panels with bevelled edges
    mid = (y0 + y1) / 2
    for (pa, pb) in [(y0 + 11, mid - 5), (mid + 5, y1 - 11)]:
        rect(im, (x0 + 8, pa, x1 - 8, pb), C('#a59670'))
        rect(im, (x0 + 9.5, pa + 1.5, x1 - 9.5, pb - 1.5), None, CREAM_H, .8)
        rect(im, (x0 + 11, pa + 3, x1 - 11, pb - 3), C('#cabb91'))
        rect(im, (x0 + 12, pa + 4.5, x1 - 12, pb - 5), None, CREAM_D, .7)
        line(im, [(x0 + 12, pa + 4.5), (x1 - 12, pa + 4.5)], CREAM_H, .6)
        # tiny motif in the panel
        cx = (x0 + x1) / 2; cy = (pa + pb) / 2
        poly(im, [(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)], CREAM_D)
        poly(im, [(cx, cy - 3), (cx + 2.3, cy), (cx, cy + 3), (cx - 2.3, cy)], CREAM_H)
    line(im, [(x0 + 7, mid), (x1 - 7, mid)], CREAM_D, 1.2)
    line(im, [(x0 + 3, y1 - 3), (x1 - 3, y1 - 3)], CREAM_EDGE, .9)
    # two forged hinges
    for hy in (y0 + 14, y1 - 18):
        if flipped:
            rect(im, (x0 - 2, hy, x0 + 8, hy + 3), CREAM_EDGE)
            ell(im, (x0 - 3, hy - 1.5, x0 + 3, hy + 4.5), C('#7e6033'))
        else:
            rect(im, (x1 - 8, hy, x1 + 2, hy + 3), CREAM_EDGE)
            ell(im, (x1 - 3, hy - 1.5, x1 + 3, hy + 4.5), C('#7e6033'))


def draw_window(im, cx, top, bottom, kind='main'):
    main = kind == 'main'
    # sized for main windows; attic passes its own numbers through same pieces
    gw = 84 if main else 72
    gh = bottom - top
    # --- dark backing silhouette for all carved parts (gives depth on blue)
    shadow = new_canvas()
    # kokoshnik crown silhouette
    crown = sym(cx, [(0, top - (112 if main else 96)), (15, top - 100), (31, top - 95),
                     (38, top - 75), (55, top - 68), (66, top - 51), (84, top - 46),
                     (94, top - 27), (113, top - 17), (115, top + 3)])
    poly(shadow, [(x + 3.0, y + 5.0) for x, y in crown], (17, 27, 33, 170))
    im.alpha_composite(shadow)
    # outer gable of the carved casing
    poly(im, crown, CREAM_EDGE)
    poly(im, [(x, y) for x, y in sym(cx, [(0, top - (108 if main else 92)), (13, top - 97),
                                        (27, top - 92), (34, top - 72), (50, top - 65),
                                        (61, top - 48), (79, top - 43), (90, top - 24),
                                        (108, top - 14), (109, top + 2)])], CREAM)
    # raised central gable field & scalloped highlight
    poly(im, sym(cx, [(0, top - 93), (22, top - 73), (40, top - 48), (53, top - 18), (55, top - 1)]), CREAM_D)
    poly(im, sym(cx, [(0, top - 88), (20, top - 70), (35, top - 46), (47, top - 18), (49, top - 2)]), CREAM_L)
    # top light rim
    line(im, [(cx, top - (110 if main else 95)), (cx + 30, top - 89), (cx + 61, top - 50),
              (cx + 95, top - 27), (cx + 111, top - 10)], CREAM_HH, 1.1)
    line(im, [(cx - 4, top - (105 if main else 91)), (cx - 25, top - 90), (cx - 59, top - 50),
              (cx - 94, top - 27), (cx - 108, top - 12)], CREAM_H, .85)
    # openwork rosette above the panes
    cy = top - (53 if main else 45)
    ell(im, (cx - 18, cy - 18, cx + 18, cy + 18), CREAM_D, CREAM_EDGE, 1.1)
    ell(im, (cx - 14, cy - 14, cx + 14, cy + 14), CREAM_H)
    ell(im, (cx - 8, cy - 8, cx + 8, cy + 8), BLUE_D, CREAM_EDGE, .9)
    ell(im, (cx - 3, cy - 3, cx + 3, cy + 3), CREAM_HH)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        px = cx + math.cos(a) * 23; py = cy + math.sin(a) * 23
        ell(im, (px - 4, py - 4, px + 4, py + 4), CREAM_D, CREAM_EDGE, .6)
        ell(im, (px - 2.2, py - 2.2, px + 2.2, py + 2.2), CREAM_H)
    # flanking carved drops / diamonds in the crown
    for s in (-1, 1):
        for k, (dx, dy, r) in enumerate([(54, -57, 6), (77, -41, 5), (91, -25, 4.5)]):
            px = cx + s * dx; py = top + dy
            poly(im, [(px, py - r), (px + r, py), (px, py + r), (px - r, py)], CREAM_EDGE)
            poly(im, [(px, py - r + 2), (px + r - 2, py), (px, py + r - 2), (px - r + 2, py)], CREAM_H)
            ell(im, (px - 1.4, py - 1.4, px + 1.4, py + 1.4), BLUE_D)
        # scroll curls at the lower outer corners of crown
        ell(im, (cx + s * 108 - 6, top - 12, cx + s * 108 + 6, top + 6), CREAM_D, CREAM_EDGE, .7)
        ell(im, (cx + s * 108 - 2.4, top - 7, cx + s * 108 + 2.4, top - 1), CREAM_H)
    # --- window casing and shutters (shutters under the trim)
    sw = 39 if main else 32
    if main:
        draw_shutter_panel(im, cx - gw / 2 - sw - 19, top - 7, cx - gw / 2 - 19, bottom + 6)
        draw_shutter_panel(im, cx + gw / 2 + 19, top - 7, cx + gw / 2 + sw + 19, bottom + 6, flipped=True)
    # cream casing
    rect(im, (cx - gw / 2 - 17, top - 16, cx + gw / 2 + 17, bottom + 16), CREAM_EDGE)
    rect(im, (cx - gw / 2 - 15, top - 14, cx + gw / 2 + 15, bottom + 14), CREAM_D)
    rect(im, (cx - gw / 2 - 12, top - 12, cx + gw / 2 + 12, bottom + 11), CREAM_L)
    rect(im, (cx - gw / 2 - 8, top - 9, cx + gw / 2 + 8, bottom + 8), CREAM)
    line(im, [(cx - gw / 2 - 14, top - 12), (cx + gw / 2 + 14, top - 12)], CREAM_HH, .95)
    line(im, [(cx - gw / 2 - 15, top - 8), (cx - gw / 2 - 15, bottom + 10)], CREAM_H, .7)
    # casing corner rosettes
    for s in (-1, 1):
        px = cx + s * (gw / 2 + 4); py = top - 3
        ell(im, (px - 4, py - 4, px + 4, py + 4), CREAM_D, CREAM_EDGE, .5)
        ell(im, (px - 1.7, py - 1.7, px + 1.7, py + 1.7), CREAM_HH)
    # --- the glass, mullions and reflection
    draw_glass(im, cx - gw / 2, top, cx + gw / 2, bottom, cols=2, rows=3, warm=False)
    # little lace curtain in top corners behind the glass (subtle)
    for s in (-1, 1):
        pts = [(cx + s * (gw / 2 - 1), top + 5), (cx + s * (gw / 2 - 21), top + 5),
               (cx + s * (gw / 2 - 16), top + 20), (cx + s * (gw / 2 - 7), top + 31),
               (cx + s * (gw / 2 - 1), top + 25)]
        poly(im, pts, C('#d6cfb4', 115))
        line(im, pts[1:4], C('#fff4cf', 170), .7)
    # lower carved apron with a pendant in the middle
    apron_top = bottom + 18
    if main:
        apron = sym(cx, [(0, apron_top + 39), (8, apron_top + 28), (22, apron_top + 24),
                         (27, apron_top + 11), (47, apron_top + 7), (55, apron_top - 1),
                         (70, apron_top - 3)])
    else:
        apron = sym(cx, [(0, apron_top + 29), (8, apron_top + 20), (18, apron_top + 17),
                         (25, apron_top + 7), (42, apron_top + 4), (51, apron_top - 1)])
    poly(im, [(x + 2.5, y + 3.5) for x, y in apron], (17, 27, 33, 145))
    poly(im, apron, CREAM_EDGE)
    poly(im, sym(cx, [(0, apron_top + (34 if main else 26)), (8, apron_top + (24 if main else 18)),
                       (20, apron_top + (19 if main else 14)), (25, apron_top + (8 if main else 6)),
                       (44, apron_top + 3), (53, apron_top - 1)]), CREAM_L)
    line(im, [(cx, apron_top + (34 if main else 26)), (cx + 23, apron_top + (8 if main else 6)),
              (cx + 50, apron_top + 2)], CREAM_HH, .85)
    # centre pendant & side lobes pierced with blue
    for dx, dy, r in [(0, 25 if main else 20, 9), (31, 11, 6), (52, 1, 4.5)]:
        for s in (-1, 1):
            if dx == 0 and s < 0: continue
            px = cx + s * dx; py = apron_top + dy
            poly(im, [(px, py - r), (px + r * .8, py), (px, py + r * 1.2), (px - r * .8, py)], CREAM_D)
            poly(im, [(px, py - r + 2), (px + r * .8 - 2, py), (px, py + r * 1.2 - 2), (px - r * .8 + 2, py)], CREAM_H)
            ell(im, (px - r * .22, py - r * .22, px + r * .22, py + r * .22), BLUE_D)
    # give the carved cream a tiny warm underside
    line(im, [(cx - (gw / 2 + 15), bottom + 22), (cx - gw * .25, bottom + 31), (cx, bottom + 35),
              (cx + gw * .25, bottom + 31), (cx + (gw / 2 + 15), bottom + 22)], CREAM_D, .75)


def draw_windows(im):
    for cx in (1156, 1390, 1624):
        draw_window(im, cx, 580, 738, 'main')
    draw_window(im, 1392, 273, 386, 'attic')


def draw_pilasters(im):
    # corner boards (the right one is in a little shade)
    draw_corner_board(im, 1007, 448, 868, 48)
    draw_corner_board(im, 1726, 448, 868, 48)
    # narrow ornament strips between the three main windows
    for cx in (1273, 1507):
        x0, x1, y0, y1 = cx - 13, cx + 13, 566, 858
        rect(im, (x0, y0, x1, y1), C('#1d4860'), BLUE_EDGE, 1.2)
        rect(im, (x0 + 2, y0 + 3, x1 - 2, y1 - 3), C('#2c6c88'))
        line(im, [(x0 + 4, y0 + 4), (x0 + 4, y1 - 4)], C('#5599b0'), .7)
        cy = y0 + 20
        while cy < y1 - 16:
            poly(im, [(cx, cy - 9), (cx + 6, cy), (cx, cy + 9), (cx - 6, cy)], CREAM_D)
            poly(im, [(cx, cy - 6), (cx + 3.3, cy), (cx, cy + 6), (cx - 3.3, cy)], CREAM_H)
            ell(im, (cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6), BLUE_M)
            cy += 31


def draw_foundation(im):
    # stone plinth under the log wall
    rect(im, (1004, 872, 1780, 915), STONE_D)
    rect(im, (1004, 872, 1780, 885), C('#262f29'))
    rnd = random.Random(88)
    for row in range(2):
        yy = 884 + row * 29
        offset = 0 if row == 0 else 38
        for i, x in enumerate(range(1008 - offset, 1782, 82)):
            if i == 0 and row == 1: continue
            x1 = min(x + 78, 1778)
            if x1 - x < 20: continue
            col = rnd.choice(['#565c4e', '#626858', '#4b5346', '#737460'])
            rect(im, (x + 1, yy + 1, x1, yy + 27), C(col), C('#343a31'), 1.3)
            rect(im, (x + 4, yy + 3, x1 - 4, yy + 9), C('#92927a', 120))
            line(im, [(x + 4, yy + 26), (x1 - 4, yy + 26)], C('#2b322b'), 1.1)
            if rnd.random() < .5:
                line(im, [(x + rnd.uniform(10, 45), yy + 9), (x + rnd.uniform(46, 66), yy + 19)], C('#3b4238', 120), .6)
        # moss creeping up from the grass line
    for _ in range(40):
        x = rnd.uniform(1008, 1776); y = rnd.uniform(899, 918); rx = rnd.uniform(2, 8)
        ell(im, (x - rx, y - 2, x + rx, y + 2.4), C(rnd.choice(['#5a6d3e', '#71854a', '#425a36']), 210))
    line(im, [(1004, 914), (1780, 914)], C('#151f1a'), 2.2)


def build():
    im = new_canvas()
    draw_roof(im)
    draw_wall(im)
    draw_bargeboards(im)
    draw_pilasters(im)
    draw_foundation(im)
    draw_windows(im)
    # contact shadow under the whole house (on the future ground layer)
    # kept separate so the izba file can stay transparent
    # downsample & colour-quantise (alpha preserved)
    small = im.resize((W, H), Image.Resampling.LANCZOS)
    arr = np.array(small)
    arr[:, :, 3] = np.where(arr[:, :, 3] < 16, 0, arr[:, :, 3]).astype(np.uint8)
    rgb = Image.fromarray(arr[:, :, :3]).quantize(colors=160, method=Image.Quantize.MEDIANCUT,
                                                   dither=Image.Dither.NONE).convert('RGB')
    out = rgb; out.putalpha(Image.fromarray(arr[:, :, 3]))
    out.save(os.path.join(OUT, '06_blue_izba.png'))
    # review on a neutral dark-pine backdrop, and a 1:1 detail crop
    bg = Image.open(os.path.join(ROOT, 'art_direction', 'v1', '00_background.png')).convert('RGB')
    bg = bg.resize((1920, 1080), Image.Resampling.LANCZOS)
    # the old image is only a colour/atmosphere reference for the review sheet,
    # not part of the saved object.
    bg = bg.filter(ImageFilter.GaussianBlur(11)).point(lambda v: int(v * .35 + 28))
    comp = bg.convert('RGBA'); comp.alpha_composite(out)
    comp.convert('RGB').save(os.path.join(REVIEW, 'izba_on_neutral.png'))
    comp.convert('RGB').crop((1020, 500, 1765, 880)).save(os.path.join(REVIEW, 'izba_detail_windows.png'))
    comp.convert('RGB').crop((1080, 170, 1710, 480)).save(os.path.join(REVIEW, 'izba_detail_gable.png'))
    print('izba saved', out.size)
    return out


if __name__ == '__main__':
    build()
