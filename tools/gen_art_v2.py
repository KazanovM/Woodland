"""WOODLAND art pass 2.
Backdrop is derived from the approved summer-village reference. All gameplay
sprites and UI textures are hand-built here so the build is reproducible.
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
ART = os.path.join(ROOT, 'Assets', 'Resources', 'Art')
UI = os.path.join(ROOT, 'Assets', 'Resources', 'UI')
PREV = os.path.join(ROOT, 'previews')
for p in (ART, UI, PREV):
    os.makedirs(p, exist_ok=True)
random.seed(1977)

SS = 4


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def canvas(w, h):
    return Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))


def box(b):
    return tuple(int(round(v * SS)) for v in b)


def ell(d, b, fill=None, outline=None, width=1):
    d.ellipse(box(b), fill=fill, outline=outline, width=max(1, int(round(width * SS))))


def poly(d, pts, fill, outline=None):
    pts = [(int(round(x * SS)), int(round(y * SS))) for x, y in pts]
    d.polygon(pts, fill=fill, outline=outline)


def line(d, pts, fill, width=1, joint='curve'):
    d.line([(int(round(x * SS)), int(round(y * SS))) for x, y in pts], fill=fill,
           width=max(1, int(round(width * SS))), joint=joint)


def rect(d, b, fill=None, outline=None, radius=0):
    b = box(b)
    if radius:
        d.rounded_rectangle(b, radius=int(radius * SS), fill=fill, outline=outline,
                             width=max(1, int(round(SS))))
    else:
        d.rectangle(b, fill=fill, outline=outline, width=max(1, SS))


def finish(img, w, h, name, folder=ART, colors=48, upscale=8):
    small = img.resize((w, h), Image.Resampling.LANCZOS)
    # Keep soft partly-transparent pixels from supersampling, but clean stray hues.
    if colors:
        alpha = small.getchannel('A')
        q = small.convert('RGB').quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                           dither=Image.Dither.NONE).convert('RGB')
        q.putalpha(alpha)
        small = q
    small.save(os.path.join(folder, name))
    small.resize((w * upscale, h * upscale), Image.Resampling.NEAREST).save(
        os.path.join(PREV, name))
    print('saved', name, small.size)


# ---------------------------------------------------------------- backdrop
def make_background():
    ref = Image.open(os.path.join(HERE, 'reference.jpg')).convert('RGB')
    w, h = ref.size
    nw = round(h * 16 / 9)
    canvas_ = Image.new('RGB', (nw, h))
    left = (nw - w) // 2
    right = nw - w - left
    # widen the clearing with mirrored side foliage so the whole reference fits 16:9
    canvas_.paste(ref.crop((0, 0, left, h)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
    canvas_.paste(ref, (left, 0))
    canvas_.paste(ref.crop((w - right, 0, w, h)).transpose(Image.FLIP_LEFT_RIGHT), (left + w, 0))
    canvas_.save(os.path.join(HERE, 'reference_16x9.png'))
    small = canvas_.resize((640, 360), Image.Resampling.LANCZOS)
    small = small.filter(ImageFilter.UnsharpMask(radius=1.1, percent=85, threshold=2))
    small = ImageEnhance.Contrast(small).enhance(1.07)
    small = ImageEnhance.Color(small).enhance(1.12)
    q = small.quantize(colors=96, method=Image.Quantize.MEDIANCUT,
                       dither=Image.Dither.NONE).convert('RGB')
    out = q.resize((480, 270), Image.Resampling.NEAREST)
    # Borderless fullscreen can be wider than 16:9 (target display is 21:9).
    # Keep the approved 480px centre intact and continue the birch forest at the sides.
    wide = Image.new('RGB', (720, 270))
    # Only the outer forest columns are mirrored, so the side extension contains
    # more birches and never duplicates a building.
    left_strip = out.crop((0, 0, 60, 270))
    right_strip = out.crop((420, 0, 480, 270))
    wide.paste(left_strip, (0, 0))
    wide.paste(left_strip.transpose(Image.FLIP_LEFT_RIGHT), (60, 0))
    wide.paste(out, (120, 0))
    wide.paste(right_strip.transpose(Image.FLIP_LEFT_RIGHT), (600, 0))
    wide.paste(right_strip, (660, 0))
    out = wide
    out.save(os.path.join(ART, 'background.png'))
    out.resize((2160, 810), Image.Resampling.NEAREST).save(os.path.join(PREV, 'background.png'))
    # soft, baked-in vignette/value separation behind the HUD corners
    print('saved background.png', out.size)


# ---------------------------------------------------------------- stump
def draw_stump():
    W = 64
    img = canvas(W, W)
    d = ImageDraw.Draw(img)
    edge = (36, 22, 12, 255)
    bark_d = (54, 32, 17, 255)
    bark = (104, 67, 35, 255)
    bark_l = (145, 96, 51, 255)
    bark_h = (186, 129, 72, 255)
    cut_d = (123, 81, 42, 255)
    cut = (189, 142, 84, 255)
    cut_l = (225, 180, 112, 255)
    # soft ground shadow and root flare
    ell(d, (2, 51, 62, 67), (13, 19, 10, 110))
    poly(d, [(10, 49), (5, 57), (1, 62), (7, 67), (18, 64), (23, 67), (42, 66),
             (47, 63), (56, 66), (63, 61), (58, 54), (54, 48)], edge)
    poly(d, [(12, 44), (55, 44), (58, 52), (53, 60), (46, 64), (17, 64), (10, 59), (7, 51)], bark)
    poly(d, [(10, 19), (54, 19), (56, 29), (55, 39), (58, 47), (55, 55), (50, 62),
             (14, 62), (9, 55), (6, 47), (9, 38), (8, 29)], bark)
    # left light plane and right shade plane of the trunk
    poly(d, [(12, 30), (22, 26), (24, 62), (13, 62), (8, 54), (10, 46)], bark_l)
    poly(d, [(43, 27), (53, 31), (54, 47), (57, 54), (50, 62), (43, 62)], bark_d)
    poly(d, [(22, 30), (33, 27), (34, 62), (24, 62)], (126, 81, 42, 255))
    poly(d, [(33, 27), (43, 29), (43, 62), (34, 62)], (93, 58, 30, 255))
    # bark furrows: broken, slightly wandering vertical ridges
    for x, y0, y1, c, wd in [(15, 27, 58, bark_d, 1.4), (19, 25, 59, bark_h, .75),
                             (27, 28, 61, bark_d, 1.6), (31, 29, 61, bark_l, .7),
                             (39, 31, 61, bark_d, 1.4), (45, 31, 59, bark_h, .65),
                             (50, 32, 57, (35, 22, 12, 255), 1.2), (12, 35, 51, (34, 22, 14, 255), 1.0)]:
        pts = []
        for k in range(9):
            yy = y0 + (y1 - y0) * k / 8
            pts.append((x + math.sin(k * 1.8 + x) * 1.3, yy))
        line(d, pts, c, wd)
    # bark plates and knots
    for (x, y, rx, ry) in [(17, 38, 2.2, 1.0), (24, 46, 2.4, 1.1), (36, 36, 2.0, .9),
                           (47, 44, 1.7, 1.2), (30, 55, 2.0, 1.0)]:
        ell(d, (x - rx, y - ry, x + rx, y + ry), None, bark_d, .8)
    ell(d, (47, 49, 55, 59), (42, 27, 14, 255), None)
    ell(d, (49, 51, 53, 56), (24, 15, 8, 255), None)
    # moss on the shaded roots, with grass sprouts
    for pts in [[(5, 56), (10, 53), (15, 57), (11, 62), (4, 61)],
                [(52, 55), (58, 52), (60, 57), (56, 62), (50, 60)],
                [(15, 59), (20, 58), (22, 62), (17, 65)]]:
        poly(d, pts, (64, 88, 35, 255))
        poly(d, [(pts[0][0] + 1, pts[0][1] + 1), (pts[1][0], pts[1][1] + 2), (pts[2][0] - 1, pts[2][1])],
             (105, 133, 49, 255))
    for x, col in [(2, (58, 92, 35, 255)), (5, (107, 143, 52, 255)), (59, (65, 101, 39, 255)),
                   (62, (109, 145, 55, 255)), (33, (89, 122, 48, 255))]:
        line(d, [(x, 64), (x + random.choice([-1, 0, 1]), 59)], col, .9)
    # top cut face, a warm sunlit ellipse with growth rings
    ell(d, (5, 0, 59, 24), edge)
    ell(d, (7, 1.5, 57, 21.5), cut_d)
    ell(d, (8.5, 2.5, 55.5, 20.5), cut)
    ell(d, (11, 4, 53, 19), cut_l, None)
    ell(d, (13, 5.2, 51, 18.2), cut, None)
    for b, c, wd in [((15, 6, 49, 17.3), cut_d, .8), ((20, 7.4, 44, 16), cut_l, .8),
                     ((24, 8.6, 40, 15), cut_d, 1.0), ((29, 9.8, 36, 13.8), cut_l, .7),
                     ((32, 10.8, 33, 12.7), cut_d, .8)]:
        ell(d, b, None, c, wd)
    # radial checks on the cut
    for pts, c in [([(33, 11), (27, 7), (22, 4)], cut_d), ([(35, 12), (44, 15), (49, 16)], cut_d),
                   ([(31, 12), (22, 17), (18, 17)], (112, 72, 38, 255)), ([(34, 12), (38, 19)], cut_d)]:
        line(d, pts, c, .85)
    # rim highlight under the bark lip
    line(d, [(9, 13), (11, 19), (19, 22), (32, 23.5), (45, 22), (54, 18), (56, 13)], (68, 43, 23, 255), 1.2)
    line(d, [(13, 4.7), (23, 2.4), (36, 2.3), (49, 4.6)], (245, 213, 149, 255), .7)
    finish(img, W, W, 'stump.png', colors=48)


# ---------------------------------------------------------------- logs
def _rings(d, cx, cy, rx, ry, seed=0, rings=4):
    cut, cut_l, cut_d = (207, 161, 99, 255), (236, 198, 137, 255), (136, 89, 47, 255)
    ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), cut_l)
    for i in range(1, rings + 1):
        f = i / (rings + .9)
        ell(d, (cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f), None,
            cut_d if i % 2 else cut, .55)
    ell(d, (cx - rx * .18, cy - ry * .18, cx + rx * .18, cy + ry * .18), cut_d)
    line(d, [(cx, cy), (cx + rx * .75, cy - ry * .55)], cut_d, .5)


def draw_log_stand(crack=0):
    W, H = 32, 48
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    edge = (34, 21, 11, 255)
    # contact shadow on the stump top
    ell(d, (1, 41, 31, 50), (23, 15, 8, 125))
    # body with slightly flared foot
    poly(d, [(3, 9), (29, 9), (30, 30), (29, 43), (27, 48), (5, 48), (3, 43), (2, 30)], edge)
    poly(d, [(4.5, 10), (14, 9), (14, 47), (5.5, 47), (3.8, 42)], (122, 80, 42, 255))
    poly(d, [(14, 9), (23, 9), (23, 47), (14, 47)], (147, 99, 52, 255))
    poly(d, [(23, 9), (28.5, 10), (28.5, 43), (26.5, 47), (23, 47)], (77, 48, 25, 255))
    # bark furrows
    for x, c, wd in [(7, (79, 50, 27, 255), 1.0), (10.5, (178, 122, 68, 255), .65),
                     (17, (95, 61, 32, 255), 1.05), (20.4, (190, 132, 76, 255), .7),
                     (25.3, (42, 26, 13, 255), 1.15)]:
        pts = [(x + math.sin(k * 1.6 + x) * .8, 12 + k * 4.4) for k in range(9)]
        line(d, pts, c, wd)
    # knots and cracks in bark
    for x, y in [(8, 23), (18.5, 34), (26, 26), (11.2, 39)]:
        ell(d, (x - 1.5, y - 1, x + 1.5, y + 1), None, (52, 32, 17, 255), .65)
    # sunlit top face
    ell(d, (1, 1, 31, 16), edge)
    ell(d, (2.4, 2, 29.6, 14.7), (137, 90, 48, 255))
    ell(d, (3, 2.3, 29, 14.3), (213, 166, 103, 255))
    _rings(d, 16, 8.2, 11.2, 4.6, rings=4)
    # lip and rim
    line(d, [(4, 11), (7, 14), (16, 15.5), (25, 14), (28, 11)], (62, 39, 21, 255), 1.15)
    line(d, [(7, 2.8), (14, 1.8), (21, 2.2), (26, 3.6)], (249, 221, 164, 255), .65)
    # pale sapwood just under the cut face
    line(d, [(4, 12), (7, 14), (16, 15.2)], (207, 159, 95, 255), .8)
    if crack >= 1:
        # first crack: a dark wedge from the cut face down the sunny side
        poly(d, [(15.4, 5), (17.7, 8), (18.5, 15), (20.3, 22), (19.5, 16), (18.2, 9)], (56, 34, 17, 255))
        line(d, [(19.8, 16), (21, 22), (20, 28)], (77, 47, 24, 255), .7)
        line(d, [(21.7, 15), (22.5, 22)], (230, 187, 122, 255), .65)
        line(d, [(15.1, 7), (13.5, 12), (13, 16)], (79, 49, 25, 255), .55)
    if crack >= 2:
        poly(d, [(11.5, 7), (15.5, 10), (17.8, 17), (17.2, 25), (14.8, 31), (15.6, 22), (13.5, 14)], (45, 27, 14, 255))
        poly(d, [(17.5, 15), (21.4, 19), (22, 29), (20.1, 24), (17.3, 21)], (50, 30, 16, 255))
        line(d, [(12, 8.4), (15, 11)], (236, 197, 133, 255), .75)
        line(d, [(18.8, 20), (19.2, 30), (18.2, 36)], (30, 18, 9, 255), .9)
        line(d, [(15.4, 24), (15.3, 34)], (208, 157, 93, 255), .65)
    finish(img, W, H, 'log_stand.png' if crack == 0 else f'log_stand_crack{crack}.png', colors=44)


def draw_log_whole(crack=0):
    W, H = 64, 32
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    edge = (34, 21, 11, 255)
    # contact shadow
    ell(d, (2, 22, 63, 32), (18, 14, 8, 100))
    # horizontal cylinder with rounded ends
    poly(d, [(8, 4), (52, 3), (59, 7), (61, 15), (59, 24), (53, 28), (10, 28), (5, 23), (4, 14), (5, 9)], edge)
    # barrel planes: sunlit top, mid, deep shadow underside
    poly(d, [(8, 5), (52, 4.5), (58, 8), (54, 11), (8, 12)], (159, 107, 57, 255))
    poly(d, [(8, 9), (55, 8), (58, 14), (56, 22), (49, 26), (12, 26), (7, 22), (6, 15)], (122, 81, 43, 255))
    poly(d, [(8, 18), (56, 17), (56, 23), (50, 27), (12, 27), (8, 23)], (81, 50, 26, 255))
    poly(d, [(10, 23), (50, 23), (48, 27), (12, 27)], (58, 35, 18, 255))
    line(d, [(12, 6.1), (34, 5.5), (52, 6.0)], (207, 150, 88, 255), .85)
    # bark plates / long furrows along the trunk
    for y, c, wd in [(11.5, (89, 56, 30, 255), .95), (15.3, (162, 108, 58, 255), .65),
                     (19.6, (82, 51, 27, 255), 1.0), (23, (55, 33, 17, 255), .85)]:
        pts = [(x, y + math.sin(x * .23 + y) * .8) for x in range(10, 55, 5)]
        line(d, pts, c, wd)
    for x, y in [(18, 14), (29, 21), (42, 12), (49, 18)]:
        ell(d, (x - 2, y - 1.2, x + 2, y + 1.2), None, (75, 47, 25, 255), .65)
    # left cut face: concentric rings with a bright lip
    ell(d, (1, 4, 18, 28), edge)
    ell(d, (2.5, 5.5, 16.5, 26.5), (133, 87, 45, 255))
    ell(d, (3.2, 6.3, 15.8, 25.7), (217, 172, 108, 255))
    _rings(d, 9.4, 16, 5.6, 8.6, rings=4)
    line(d, [(4, 7), (10, 6), (15.3, 8)], (250, 218, 153, 255), .7)
    line(d, [(8, 26), (14, 25.8), (17.5, 23)], (64, 40, 20, 255), .9)
    if crack >= 1:
        line(d, [(24, 6), (29, 10), (31, 16), (30, 20)], (50, 30, 14, 255), 1.1)
        line(d, [(29, 10), (35, 13), (39, 12)], (65, 38, 19, 255), .7)
        line(d, [(31.5, 12), (37, 15)], (236, 188, 118, 255), .65)
    if crack >= 2:
        poly(d, [(24, 5), (31, 9.5), (34, 16), (33, 24), (37, 28), (28, 27), (29, 20), (27, 14)], (42, 25, 12, 255))
        line(d, [(34, 18), (41, 22), (46, 21)], (39, 23, 11, 255), .9)
        line(d, [(33, 25), (39, 27)], (208, 153, 88, 255), .7)
    finish(img, W, H, 'log_whole.png' if crack == 0 else f'log_crack{crack}.png', colors=42)


def draw_half(left=True):
    W, H = 32, 24
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    edge = (34, 21, 11, 255)
    # contact shadow
    ell(d, (1, 17, 31, 24), (20, 13, 7, 100))
    # bark back, white sapwood split face, warm heartwood to one side
    if left:
        poly(d, [(2, 7), (10, 4), (17, 6), (20, 12), (19, 20), (12, 22), (4, 21), (1, 15)], edge)
        poly(d, [(2.5, 8), (9, 5), (13, 7), (15, 11), (15, 20), (10, 21), (4, 19), (2, 14)], (110, 73, 41, 255))
        poly(d, [(13, 7), (18, 8), (23, 11), (24, 16), (21, 21), (15, 20), (15, 13)], (237, 211, 158, 255))
        poly(d, [(17, 9), (21, 11), (23, 15), (22, 19), (18, 20), (16, 16), (16, 11)], (224, 185, 123, 255))
        poly(d, [(17, 11), (20, 12), (22, 15), (21, 18), (18, 19), (17, 15)], (197, 148, 88, 255))
        line(d, [(15, 8), (15.4, 15), (15.4, 21)], (116, 74, 38, 255), .8)
        line(d, [(18, 12), (20, 14), (20, 17)], (153, 105, 58, 255), .7)
        line(d, [(6, 7), (12, 6.5)], (212, 157, 93, 255), .7)
        line(d, [(8, 11), (13, 10)], (80, 49, 25, 255), .7)
        line(d, [(9, 20), (15, 20.7)], (59, 37, 20, 255), .8)
    else:
        poly(d, [(30, 5), (23, 4), (16, 7), (12, 12), (13, 20), (20, 22), (27, 21), (31, 15)], edge)
        poly(d, [(30, 6), (23, 5), (18, 8), (16, 12), (16, 20), (21, 21), (27, 20), (30, 15)], (103, 68, 38, 255))
        poly(d, [(12, 12), (15, 8), (20, 9), (22, 14), (21, 21), (17, 22), (13, 20)], (234, 208, 152, 255))
        poly(d, [(13, 12), (17, 10), (19, 13), (19, 20), (16, 21), (13, 19)], (216, 177, 115, 255))
        poly(d, [(14, 13), (17, 12), (18, 15), (18, 19), (15, 20), (14, 18)], (194, 143, 82, 255))
        line(d, [(20, 9), (20, 15), (21, 21)], (112, 71, 37, 255), .8)
        line(d, [(15, 15), (16, 17)], (147, 99, 54, 255), .7)
        line(d, [(22, 6.5), (28, 8)], (209, 153, 88, 255), .7)
        line(d, [(18, 10), (23, 9)], (78, 47, 23, 255), .7)
        line(d, [(16, 20.7), (22, 21)], (57, 35, 18, 255), .8)
    finish(img, W, H, 'log_half_left.png' if left else 'log_half_right.png', colors=40)


# ---------------------------------------------------------------- chip
def draw_chip():
    W = H = 8
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    poly(d, [(0.5, 6.5), (2, 1.6), (5.3, 0.8), (7.5, 3.8), (5.7, 7.3)], (60, 37, 19, 255))
    poly(d, [(1.5, 6.2), (2.7, 2.2), (5, 1.5), (6.4, 3.8), (5, 6.5)], (192, 143, 83, 255))
    poly(d, [(2.6, 6), (3.1, 2.7), (4.8, 2.2), (5.5, 3.8)], (227, 186, 119, 255))
    line(d, [(3.5, 5.5), (4.5, 3.5)], (130, 87, 45, 255), .45)
    finish(img, W, H, 'wood_chip.png', colors=16, upscale=12)


# ---------------------------------------------------------------- axe + first-person hand
def draw_axe_body():
    W, H = 72, 112
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    # ---------- wooden haft, slanting slightly to the right at the grip
    haft_edge = (32, 20, 10, 255)
    poly(d, [(34, 22), (42, 20), (48, 62), (51, 87), (45, 93), (39, 85), (38, 59)], haft_edge)
    poly(d, [(35.5, 22.5), (40.5, 21.5), (46.5, 64), (48.5, 86), (44.5, 89), (40.5, 84), (39, 58)], (153, 101, 51, 255))
    poly(d, [(37.5, 23), (40, 22.5), (45.3, 64), (47.2, 84), (44.8, 86.5), (42.7, 80), (40.4, 57)], (198, 142, 78, 255))
    poly(d, [(43.5, 22), (45.5, 62), (48, 84), (46.2, 88), (44, 78), (42.2, 57)], (112, 72, 36, 255))
    for k in range(6):
        y = 28 + k * 10
        line(d, [(37 + k * .55, y), (38 + k * .55, y + 4)], (113, 73, 36, 255), .55)
    # ---------- forged steel head (bearded, blade to the left)
    edge = (25, 30, 34, 255)
    steel_d = (65, 77, 86, 255)
    steel = (121, 136, 148, 255)
    steel_l = (181, 196, 204, 255)
    steel_h = (231, 241, 242, 255)
    poly(d, [(37, 7), (45, 6), (50, 9), (52, 19), (50, 28), (44, 31), (38, 30), (32, 35),
             (24, 38), (16, 38), (9, 34), (4, 28), (1, 21), (4, 16), (10, 10), (20, 6), (29, 4)], edge)
    poly(d, [(37, 8), (44, 7.3), (48.7, 10.5), (50.3, 19), (48.7, 27), (43, 29.7), (37, 28.7),
             (30, 33.5), (23, 36), (16.5, 36.3), (10, 32.6), (5.5, 27), (3.2, 21), (6, 16.3),
             (11.5, 11.3), (20.5, 7.4), (29, 5.2)], steel)
    # heavy top bevel, the cutting edge on the left and the bearded lower cheek
    poly(d, [(6, 16), (12, 10.5), (21, 6.8), (30, 4.8), (36, 7.5), (31, 12), (22, 14), (15, 19), (11, 24)], steel_l)
    poly(d, [(4, 21), (6.5, 16), (12, 12), (15, 19), (12, 27), (6.5, 27)], (207, 221, 227, 255))
    line(d, [(5.2, 17), (3.4, 21), (5.2, 25), (8, 29), (13, 33), (18, 35.2), (24, 35.4), (30, 32.5), (36, 28.5)],
         steel_h, 1.15)
    poly(d, [(23, 35), (31, 32), (39, 28), (44, 28.7), (42, 23), (36, 26), (29, 29.5), (22, 30.5)], steel_d)
    poly(d, [(36, 8), (41, 7.4), (46, 9), (46, 11), (39, 12.2), (33, 16.5), (24, 19.6), (17, 23.5), (21, 17), (29, 12.8)], (154, 169, 180, 255))
    line(d, [(10, 33), (16, 34.5), (24, 34), (31, 30.5)], (66, 77, 86, 255), .6)
    # eye of the axe: dark socket with steel collar and a few scratches
    poly(d, [(35, 13), (44, 12), (46, 25), (39, 27), (33, 25), (32, 17)], (36, 44, 51, 255))
    poly(d, [(36, 13.6), (43.5, 13), (44.8, 24.5), (39.5, 25.6), (34.3, 24), (33.6, 17.5)], (99, 112, 124, 255))
    poly(d, [(38, 15), (42.5, 14.7), (43.5, 23.5), (39.5, 24), (36, 22.7), (35.7, 17.8)], (164, 178, 188, 255))
    ell(d, (37, 15.5, 43, 24), (38, 46, 52, 255))
    poly(d, [(35.5, 13.5), (37, 13), (37.5, 25.2), (35.8, 24)], (57, 68, 77, 255))
    line(d, [(10, 13), (15, 9.8), (22, 7.6)], (244, 250, 248, 255), .7)
    for pts in [[(8, 20), (11, 22)], [(12, 29), (17, 31)], [(27, 20), (33, 17)], [(42, 20), (44, 21)]]:
        line(d, pts, (223, 235, 238, 255), .5)
    # leather wrap around the grip: keeps hand contact believable
    for y in range(80, 102, 3):
        line(d, [(41.5, y), (48.5, y + 1.2)], (77, 47, 25, 255), 1.25)
        line(d, [(41.5, y + 1.4), (48.5, y + 2.6)], (183, 128, 70, 255), .45)
    finish(img, W, H, 'axe.png', colors=48)


def draw_hand():
    W, H = 72, 112
    img = canvas(W, H)
    d = ImageDraw.Draw(img)
    # linen sleeve coming in from bottom-right
    edge = (44, 37, 26, 255)
    poly(d, [(43, 112), (53, 82), (60, 77), (72, 80), (72, 104), (62, 112)], edge)
    poly(d, [(44.5, 110), (54.5, 84), (61, 79.5), (71, 82), (71, 102), (61.5, 110)], (190, 176, 139, 255))
    poly(d, [(47, 108), (59, 100), (64, 88), (68, 86), (70, 95), (61, 104), (53, 110)], (221, 208, 174, 255))
    poly(d, [(59, 82), (62, 80), (67, 83), (64, 88), (58, 92), (54, 95)], (132, 114, 83, 255))
    # blue embroidered cuff matching the painted izba
    poly(d, [(47.5, 101), (57.5, 93), (66, 95), (58, 104), (49, 111)], (52, 83, 116, 255))
    for k in range(3):
        line(d, [(51 + k * 3, 103.5 - k * 2.1), (54.5 + k * 3, 106 - k * 2.2)], (196, 204, 168, 255), .7)
    # wrist and fist
    poly(d, [(40, 72), (51, 75), (55, 83), (49, 97), (42, 95), (37, 85)], edge)
    poly(d, [(41, 73), (50.5, 76), (53.5, 83), (48, 95), (42, 93), (38, 84)], (181, 126, 81, 255))
    poly(d, [(41.5, 74.5), (47.5, 76), (50, 81), (45.5, 85), (39.5, 83)], (222, 166, 115, 255))
    # four fingers wrapped across the handle
    for i, yy in enumerate([75.5, 80, 84.5, 89]):
        ell(d, (37 - i * .5, yy, 49 - i * .9, yy + 5.7), edge, None)
        ell(d, (38 - i * .5, yy + .7, 48 - i * .9, yy + 4.9), (205, 146, 97, 255) if i < 2 else (174, 116, 72, 255), None)
        line(d, [(40.5, yy + 3), (46 - i * .5, yy + 3.3)], (123, 73, 44, 255), .65)
    # thumb on the near side
    poly(d, [(43, 69), (47, 70.5), (51, 76), (49, 81), (45.5, 79), (42, 74)], edge)
    poly(d, [(43.8, 70.5), (47, 72), (50, 76.5), (48.5, 79.5), (45.6, 77.8), (43, 74)], (223, 166, 113, 255))
    line(d, [(45, 72.5), (48, 76)], (241, 197, 147, 255), .65)
    finish(img, W, H, 'hand.png', colors=40)


# ---------------------------------------------------------------- UI art
def make_ui():
    # 32x32 nine-slice walnut panel
    for name, dark in [('ui_panel.png', False), ('ui_panel_soft.png', True)]:
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        base = (54, 33, 22, 246) if not dark else (29, 24, 20, 210)
        rect(d, (0, 0, 32, 32), (24, 17, 12, 255), radius=5)
        rect(d, (1.3, 1.3, 30.7, 30.7), (167, 118, 64, 255), radius=4)
        rect(d, (2.3, 2.3, 29.7, 29.7), base, radius=3.6)
        # subtle plank grain + bevel
        for k in range(4):
            yy = 9 + k * 5
            line(d, [(5, yy), (27, yy + .5)], (76, 48, 29, 255) if not dark else (49, 38, 28, 255), .6)
        line(d, [(6, 4), (26, 4)], (199, 152, 92, 255) if not dark else (98, 76, 52, 255), .6)
        line(d, [(6, 28), (26, 28)], (20, 14, 10, 255), .8)
        # forged corner studs
        for x, y in [(5, 5), (27, 5), (5, 27), (27, 27)]:
            ell(d, (x - 1.4, y - 1.4, x + 1.4, y + 1.4), (31, 24, 18, 255))
            ell(d, (x - .75, y - .75, x + .75, y + .75), (174, 135, 80, 255))
        finish(img, 32, 32, name, folder=UI, colors=48, upscale=8)

    # button states
    for name, top, bottom in [('ui_button.png', (125, 85, 49, 255), (83, 52, 29, 255)),
                              ('ui_button_hover.png', (166, 115, 63, 255), (112, 72, 39, 255)),
                              ('ui_button_active.png', (76, 50, 31, 255), (112, 78, 46, 255))]:
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        rect(d, (0, 0, 32, 32), (30, 20, 12, 255), radius=5)
        rect(d, (1, 1, 31, 31), top, radius=4)
        rect(d, (2.2, 2.2, 29.8, 29.8), bottom, radius=3.5)
        line(d, [(5, 3), (27, 3)], (224, 177, 108, 255), .8)
        line(d, [(5, 29), (27, 29)], (38, 24, 14, 255), 1.2)
        if name == 'ui_button.png':
            ell(d, (4.5, 4.5, 7.5, 7.5), (201, 156, 94, 255))
            ell(d, (24.5, 24.5, 27.5, 27.5), (61, 39, 22, 255))
        finish(img, 32, 32, name, folder=UI, colors=40, upscale=8)

    # thin progress rail
    img = canvas(64, 8)
    d = ImageDraw.Draw(img)
    rect(d, (0, 0, 64, 8), (24, 16, 11, 255), radius=3)
    rect(d, (1, 1, 63, 7), (68, 44, 28, 255), radius=2)
    finish(img, 64, 8, 'ui_bar_bg.png', folder=UI, colors=24)
    img = canvas(64, 8)
    d = ImageDraw.Draw(img)
    rect(d, (0, 0, 64, 8), (27, 30, 15, 255), radius=3)
    rect(d, (1, 1, 63, 7), (116, 147, 54, 255), radius=2)
    rect(d, (1, 1, 63, 3), (177, 193, 88, 255), radius=1.5)
    finish(img, 64, 8, 'ui_bar_fill.png', folder=UI, colors=24)

    # HUD pictograms: coin, leaf-XP, log
    img = canvas(16, 16)
    d = ImageDraw.Draw(img)
    ell(d, (1, 1, 15, 15), (57, 35, 17, 255))
    ell(d, (2, 2, 14, 14), (219, 161, 55, 255))
    ell(d, (3.2, 3.2, 12.8, 12.8), (249, 211, 98, 255))
    ell(d, (5, 5, 11, 11), (226, 168, 58, 255))
    line(d, [(8, 5.5), (8, 10.5)], (156, 102, 35, 255), 1.1)
    line(d, [(6, 8), (10, 8)], (156, 102, 35, 255), .9)
    finish(img, 16, 16, 'ui_coin.png', folder=UI, colors=20)
    img = canvas(16, 16)
    d = ImageDraw.Draw(img)
    poly(d, [(2, 13), (3.2, 5), (8, 1.5), (13, 3), (14, 5.5), (10, 11)], (28, 49, 21, 255))
    poly(d, [(3, 12), (4, 6), (8, 3), (12, 4), (9, 10)], (109, 151, 57, 255))
    line(d, [(4.5, 11), (8, 3.5)], (198, 203, 97, 255), .9)
    line(d, [(7, 7.5), (10, 8.5)], (51, 87, 34, 255), .8)
    finish(img, 16, 16, 'ui_leaf.png', folder=UI, colors=20)


if __name__ == '__main__':
    make_background()
    draw_stump()
    for c in (0, 1, 2):
        draw_log_stand(c)
        draw_log_whole(c)
    draw_half(True)
    draw_half(False)
    draw_chip()
    draw_axe_body()
    draw_hand()
    make_ui()
    print('WOODLAND art v2 complete')
