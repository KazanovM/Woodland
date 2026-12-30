"""WOODLAND visual redesign — style frame v1.
A hi-bit 1280x540 (21:9) composition on a new, non-mirrored crop of the approved
reference. Foreground gameplay sprites are redrawn from scratch on the same
pixel grid as the backdrop (no 480p sprites mixed into a 960p background).
Run: python tools/style_frame_v1.py
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import gen_art_v2 as ga

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TOOLS = os.path.join(ROOT, 'tools')
REF = os.path.join(TOOLS, 'reference.jpg')
OUT = os.path.join(ROOT, 'art_direction', 'v1')
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, 'sprites'), exist_ok=True)
FONT = os.path.join(TOOLS, 'fonts', 'PressStart2P.ttf')
random.seed(42)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(h, a=255):
    return rgb(h) + (a,)


def save_layer(img, name):
    img.save(os.path.join(OUT, 'sprites', name + '.png'))


def finish(img, w, h, name, colors=72, dither=Image.Dither.NONE):
    small = img.resize((w, h), Image.Resampling.LANCZOS)
    alpha = small.getchannel('A')
    rgbim = small.convert('RGB').quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                           dither=dither).convert('RGB')
    rgbim.putalpha(alpha)
    save_layer(rgbim, name)
    return rgbim


# ------------------------------------------------------------------ backdrop
def build_background():
    ref = Image.open(REF).convert('RGB')
    # 1248x832 -> 1280x853, then a native 21:9 crop.  This avoids mirrored
    # side strips: the wide image is a real part of the reference painting.
    h_scaled = round(ref.height * 1280 / ref.width)
    big = ref.resize((1280, h_scaled), Image.Resampling.LANCZOS)
    top = 150
    bg = big.crop((0, top, 1280, top + 540))
    bg = bg.filter(ImageFilter.UnsharpMask(radius=0.85, percent=68, threshold=2))
    bg = ImageEnhance.Contrast(bg).enhance(1.045)
    bg = ImageEnhance.Color(bg).enhance(1.07)
    bg = bg.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    bg.save(os.path.join(OUT, '00_background.png'))
    return bg


# ------------------------------------------------------------------ stump
def draw_stump():
    W = H = 200
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    edge = rgba('1d130e'); deep = rgba('2b1a10'); bark_d = rgba('49301b'); bark = rgba('654324')
    bark_m = rgba('7e532e'); bark_l = rgba('9a6739'); bark_h = rgba('bd8247'); bark_hh = rgba('e0ac63')
    cut_d = rgba('8a5c33'); cut = rgba('b9854d'); cut_l = rgba('d9a96a'); cut_h = rgba('f0c98d'); cut_hh = rgba('ffe3ae')

    # ground contact shadow (soft, alpha kept for compositing)
    ga.ell(d, (3, 171, 197, 199), (11, 20, 10, 145))
    ga.ell(d, (16, 178, 184, 199), (8, 15, 8, 165))

    # root flairs
    ga.poly(d, [(28, 148), (15, 166), (3, 185), (10, 196), (24, 196), (35, 187),
                (40, 199), (65, 199), (76, 191), (89, 199), (112, 199), (126, 189),
                (138, 197), (161, 199), (175, 190), (185, 198), (198, 184), (188, 167),
                (179, 151)], edge)
    ga.poly(d, [(24, 149), (13, 167), (6, 183), (14, 192), (26, 189), (39, 183),
                (45, 193), (68, 193), (79, 186), (91, 193), (111, 193), (127, 185),
                (141, 192), (160, 193), (178, 186), (194, 183), (185, 165), (176, 149)],
            bark_d)

    # main trunk silhouette
    body = [(24, 40), (51, 48), (92, 50), (128, 48), (166, 40), (180, 58), (181, 80),
            (179, 101), (184, 127), (183, 150), (174, 177), (153, 190), (120, 190),
            (99, 181), (82, 190), (47, 189), (29, 174), (19, 150), (22, 124), (19, 100),
            (21, 76)]
    ga.poly(d, body, bark)

    # big form planes: light on left, half-tone middle, deep shadow right
    ga.poly(d, [(25, 59), (61, 53), (69, 70), (67, 99), (73, 130), (68, 163), (59, 183),
                (35, 180), (25, 160), (26, 128), (23, 105), (25, 82)], bark_l)
    ga.poly(d, [(35, 70), (52, 60), (55, 78), (53, 103), (57, 128), (54, 159), (48, 179),
                (35, 175), (32, 153), (34, 125), (31, 100), (34, 82)], bark_m)
    ga.poly(d, [(69, 56), (114, 54), (118, 86), (113, 116), (117, 149), (110, 178),
                (86, 183), (72, 169), (74, 141), (70, 110), (71, 82)], bark_m)
    ga.poly(d, [(117, 55), (157, 56), (171, 72), (174, 98), (169, 118), (176, 148),
                (168, 171), (145, 182), (120, 178), (113, 152), (118, 122), (115, 88)], bark_d)
    ga.poly(d, [(144, 58), (164, 58), (172, 74), (172, 94), (165, 108), (171, 139),
                (163, 166), (144, 175), (136, 151), (143, 119), (138, 90)], bark_d)

    # sunlit strips along the left bark ridges
    ga.poly(d, [(40, 70), (49, 63), (51, 81), (48, 103), (51, 125), (49, 150), (44, 170),
                (38, 170), (38, 145), (36, 124), (39, 102), (37, 82)], bark_h)
    ga.poly(d, [(76, 66), (85, 62), (87, 91), (84, 120), (88, 148), (84, 170), (77, 172),
                (75, 146), (78, 119), (74, 92)], (126, 85, 47, 255))
    ga.poly(d, [(119, 66), (131, 65), (133, 86), (128, 112), (133, 141), (129, 164),
                (119, 166), (117, 142), (121, 114), (117, 88)], (85, 55, 31, 255))

    # wavy bark furrows: dark groove + a narrow warm ridge beside it
    for x, y0, y1, col, wd, sway in [
            (32, 68, 176, bark_d, 1.6, 1.2), (45, 68, 177, rgba('4a2d19'), 1.9, 1.4),
            (58, 61, 180, rgba('442a17'), 2.1, 1.6), (72, 60, 178, rgba('3f2715'), 2.1, 1.8),
            (89, 57, 180, rgba('422a18'), 1.8, 1.3), (104, 60, 181, rgba('3f2715'), 2.0, 1.7),
            (122, 61, 177, rgba('342015'), 2.1, 1.3), (137, 60, 175, rgba('382217'), 1.9, 1.4),
            (153, 64, 174, rgba('2e1b12'), 2.0, 1.2), (166, 72, 171, rgba('2c1a12'), 1.7, 1.0)]:
        pts = [(x + math.sin(k * 0.67 + x * 0.21) * sway, y0 + (y1 - y0) * k / 13) for k in range(14)]
        ga.line(d, pts, col, wd)
    for x, y0, y1, col in [(27, 75, 166, bark_h), (36, 80, 167, rgba('ca9155')),
                            (48, 77, 170, rgba('d09a5a')), (63, 77, 171, rgba('b27d49')),
                            (82, 75, 170, rgba('a57140')), (96, 82, 166, rgba('996638')),
                            (113, 81, 166, rgba('845730')), (146, 83, 164, rgba('72502f'))]:
        pts = [(x + math.sin(k * 0.62 + x * 0.19) * 1.25, y0 + (y1 - y0) * k / 12) for k in range(13)]
        ga.line(d, pts, col, 0.72)

    # broken bark plates, knots and cracks
    for x, y, rx, ry, col in [(53, 98, 5.2, 2.2, bark_d), (71, 117, 5.0, 2.4, rgba('4a2d19')),
                               (91, 89, 4.2, 1.8, rgba('392213')), (104, 137, 5.3, 2.5, rgba('332015')),
                               (127, 92, 4.0, 2.0, rgba('2b1b12')), (143, 127, 5.1, 2.3, rgba('2d1c13')),
                               (158, 106, 4.6, 2.2, rgba('2b1a12')), (38, 133, 4.0, 1.7, rgba('704821'))]:
        ga.ell(d, (x - rx, y - ry, x + rx, y + ry), col, None)
        ga.line(d, [(x - rx * .6, y - ry * .4), (x + rx * .25, y - ry * .7)], bark_h, .45)
    # deep main split on the left of the trunk
    ga.line(d, [(58, 62), (55, 78), (58, 92), (55, 108), (59, 123), (55, 140), (60, 156), (58, 173)],
            rgba('2d1a10'), 1.6)
    ga.line(d, [(60, 74), (57, 91), (60, 106), (57, 122), (61, 139), (58, 155)], rgba('d7a15e'), .7)
    # knot with growth rings
    for rx, ry, col in [(7.2, 6.2, rgba('342116')), (5.4, 4.7, rgba('76502d')), (3.9, 3.4, rgba('2f1d13')),
                        (2.3, 2.0, rgba('8a6037'))]:
        ga.ell(d, (132 - rx, 148 - ry, 132 + rx, 148 + ry), col if rx == 7.2 else None,
               None if col in (rgba('342116'), rgba('76502d'), rgba('8a6037')) else col, 1.0)
    ga.ell(d, (116, 139, 132, 156), None, rgba('2e1d14'), 1.25)
    ga.ell(d, (122, 143, 143, 155), None, rgba('4d2e1a'), .9)
    ga.ell(d, (129, 145, 136, 152), rgba('2b1b12'), None)

    # moss colonies low on both roots
    for pts, c in [([(6, 175), (16, 169), (29, 172), (38, 186), (29, 195), (11, 193), (3, 185)], rgba('314b25')),
                   ([(15, 173), (22, 170), (30, 178), (26, 187), (16, 188)], rgba('557637')),
                   ([(36, 182), (45, 182), (50, 190), (41, 196), (34, 190)], rgba('3e5f2e')),
                   ([(157, 180), (177, 174), (191, 179), (196, 188), (181, 196), (165, 192)], rgba('304923')),
                   ([(163, 181), (174, 178), (180, 184), (173, 191), (164, 189)], rgba('557637')),
                   ([(140, 186), (147, 183), (156, 190), (148, 196)], rgba('3e5f2e'))]:
        ga.poly(d, pts, c)
    for _ in range(80):
        x = random.choice([random.uniform(3, 37), random.uniform(153, 196)])
        y = random.uniform(174, 193)
        if y < 177 or random.random() < .75:
            c = random.choice([rgba('3c592d'), rgba('5e803a'), rgba('7a9a48'), rgba('2b4022')])
            ga.ell(d, (x, y, x + random.uniform(1.1, 2.4), y + random.uniform(.7, 1.5)), c)

    # grass tufts overlapping the contact line
    for x, y, h, c in [(24, 195, 16, rgba('32512b')), (32, 194, 11, rgba('5d823b')),
                       (43, 196, 14, rgba('41642f')), (81, 191, 10, rgba('527735')),
                       (167, 194, 17, rgba('32512b')), (176, 194, 11, rgba('668c40')),
                       (187, 190, 14, rgba('3d5f2f')), (111, 193, 9, rgba('6a9041'))]:
        ga.line(d, [(x, y), (x - 2, y - h * .55), (x - 4, y - h)], c, 1.0)
        ga.line(d, [(x + 1, y), (x + 2, y - h * .6), (x + 3, y - h * .85)], c, .8)

    # ---- the cut face: perspective ellipse with concentric growth rings
    ga.ell(d, (9, 6, 191, 88), edge)
    ga.ell(d, (12, 8, 188, 86), rgba('4c2e1b'))
    ga.ell(d, (15, 10, 185, 84), rgba('8d6036'))
    ga.ell(d, (18, 12, 182, 82), cut)
    ga.ell(d, (22, 14, 178, 80), cut_l)
    ga.ell(d, (24, 15, 176, 79), cut)
    ga.ell(d, (27, 17, 173, 78), cut_l)
    # growth rings: slightly offset centre, varied colour / thickness
    for i, (cx, cy, rx, ry, col, wd) in enumerate([
            (100, 47, 73, 29, cut_d, 1.1), (100.6, 46.4, 67, 26.2, cut_h, 1.0),
            (99.4, 47.2, 61, 23.4, cut_d, 1.15), (99.7, 46.6, 54, 20.3, cut_h, 1.0),
            (100, 47, 48, 17.5, rgba('96673a'), 1.2), (100.2, 46.2, 41, 14.8, cut_hh, 1.0),
            (100, 47.2, 35, 12.3, rgba('8b5d33'), 1.2), (99.5, 46.6, 29, 10, cut_hh, 1.0),
            (100, 47, 23, 7.8, rgba('8d5d32'), 1.15), (100, 47, 16, 5.3, rgba('ffe6ae'), 1.0),
            (99.5, 47.5, 10.5, 3.5, rgba('79502d'), 1.1), (100, 47.2, 6, 2.1, cut_d, 1.0)]):
        ga.ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), None, col, wd)
    # central pith + radial cracks
    ga.ell(d, (94, 43, 106, 52), rgba('b78349'), None)
    ga.ell(d, (97.2, 44.5, 102.8, 50.5), rgba('5d3a21'), None)
    for pts, wd in [([(98, 45), (77, 33), (64, 22), (51, 21)], 1.05),
                    ([(101, 43), (116, 30), (134, 28), (144, 22)], 1.0),
                    ([(103, 48), (128, 50), (149, 61), (170, 66)], 1.15),
                    ([(99, 50), (79, 55), (58, 66), (38, 68)], 1.05),
                    ([(96, 48), (85, 62), (81, 74)], 0.8),
                    ([(105, 45), (125, 39), (140, 36)], 0.75),
                    ([(91, 49), (74, 48), (55, 46)], 0.65)]:
        ga.line(d, pts, rgba('57341e'), wd)
        # light raised lip next to the crack
        ga.line(d, [(x + .8, y + .35) for x, y in pts], rgba('f4d291'), .45)
    # warm rim on upper-left, shadow lip on lower-right
    ga.line(d, [(31, 27), (55, 15), (86, 10), (118, 10)], rgba('ffe7b0'), .9)
    ga.line(d, [(122, 14), (154, 20), (177, 35), (184, 52)], rgba('e2b579'), .75)
    ga.line(d, [(33, 72), (58, 82), (96, 86), (136, 83), (165, 74), (184, 62)], rgba('402619'), 1.25)
    # small moss dots at rim / decorative splinter
    ga.ell(d, (145, 71, 154, 77), rgba('486334'), None)
    ga.ell(d, (150, 74, 157, 78), rgba('72904b'), None)
    ga.ell(d, (29, 60, 36, 65), rgba('5b773a'), None)
    return finish(img, W, H, 'stump', colors=64)


def draw_log_stand():
    W, H = 112, 172
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    edge = rgba('1d130e'); bark_d = rgba('382316'); bark = rgba('624222'); bark_m = rgba('80542d')
    bark_l = rgba('a16c3c'); bark_h = rgba('c48a50'); bark_hh = rgba('e0aa68')
    cut_d = rgba('916237'); cut = rgba('bb8a51'); cut_l = rgba('d7a86a'); cut_h = rgba('f0cd91'); cut_hh = rgba('ffe7b5')

    # tiny contact shadow; it will sit on the stump top
    ga.ell(d, (9, 161, 103, 176), (24, 16, 10, 120))
    # trunk silhouette
    ga.poly(d, [(10, 25), (51, 31), (86, 29), (102, 24), (105, 52), (103, 77), (105, 102),
                (104, 127), (102, 150), (94, 164), (78, 168), (54, 167), (30, 168), (16, 158),
                (9, 143), (8, 120), (10, 98), (7, 75), (9, 50)], edge)
    ga.poly(d, [(12, 30), (49, 35), (86, 33), (100, 28), (102, 53), (101, 76), (103, 101),
                (102, 127), (100, 149), (91, 161), (77, 164), (54, 163), (30, 164), (19, 155),
                (13, 142), (12, 119), (14, 98), (11, 75), (13, 50)], bark)
    # light and shade planes
    ga.poly(d, [(14, 42), (38, 37), (44, 52), (42, 79), (46, 105), (43, 132), (38, 151),
                (20, 151), (15, 138), (15, 115), (17, 96), (14, 75)], bark_l)
    ga.poly(d, [(21, 48), (33, 43), (36, 57), (34, 81), (37, 106), (34, 131), (31, 149),
                (22, 147), (20, 129), (22, 107), (20, 81)], bark_h)
    ga.poly(d, [(43, 37), (67, 34), (68, 57), (66, 82), (68, 109), (65, 137), (62, 156),
                (43, 154), (42, 132), (45, 106), (41, 81), (43, 57)], bark_m)
    ga.poly(d, [(68, 35), (92, 33), (99, 44), (98, 68), (96, 92), (99, 120), (96, 144),
                (88, 159), (68, 158), (66, 137), (70, 109), (67, 82), (69, 57)], bark_d)
    ga.poly(d, [(91, 34), (100, 30), (102, 52), (100, 75), (102, 101), (100, 150),
                (92, 160), (88, 145), (94, 120), (91, 96), (94, 72)], rgba('2e1d13'))

    # bark furrows and lit edges
    for x, y0, y1, col, wd, sw in [(20, 46, 151, bark_d, 1.5, 1.0), (29, 40, 153, rgba('472b18'), 1.7, 1.0),
                                    (39, 39, 154, rgba('3b2415'), 2.0, 1.3), (51, 35, 153, rgba('452a17'), 1.9, 1.4),
                                    (60, 36, 153, rgba('3c2415'), 1.7, 1.2), (72, 36, 153, rgba('2f1d12'), 2.0, 1.25),
                                    (85, 35, 152, rgba('29190f'), 2.0, 1.15), (94, 42, 151, rgba('271810'), 1.7, 1.0)]:
        pts = [(x + math.sin(k * .72 + x * .23) * sw, y0 + (y1 - y0) * k / 11) for k in range(12)]
        ga.line(d, pts, col, wd)
    for x, y0, y1, col, wd in [(17, 52, 145, bark_h, .85), (25, 48, 145, bark_hh, .65),
                               (34, 48, 146, bark_h, .8), (47, 45, 146, rgba('bd854d'), .7),
                               (56, 46, 146, rgba('a06b3c'), .55), (80, 47, 143, rgba('986638'), .6)]:
        pts = [(x + math.sin(k * .64 + x * .21) * 1.1, y0 + (y1 - y0) * k / 10) for k in range(11)]
        ga.line(d, pts, col, wd)
    # small bark plates and knots
    for x, y, rx, ry, col in [(31, 79, 3.6, 2.0, bark_d), (47, 102, 4.0, 2.2, rgba('3b2415')),
                               (58, 66, 3.0, 1.7, rgba('472b18')), (84, 85, 3.6, 2.1, rgba('291810')),
                               (78, 131, 3.2, 1.7, rgba('2e1c12')), (24, 121, 3.2, 1.7, rgba('4f301a'))]:
        ga.ell(d, (x - rx, y - ry, x + rx, y + ry), col)
        ga.line(d, [(x - rx * .7, y - ry * .5), (x + rx * .2, y - ry * .8)], bark_h, .45)
    ga.ell(d, (80, 56, 92, 67), rgba('2a1a10'), None)
    ga.ell(d, (82, 58, 90, 65), None, rgba('79512d'), 1.0)
    ga.ell(d, (84, 60, 88, 63), rgba('2d1b11'), None)
    ga.line(d, [(28, 67), (25, 74), (27, 81), (24, 89), (28, 98)], rgba('382215'), 1.1)

    # top cut face, tilted slightly to match the reference ellipse
    ga.ell(d, (3, 2, 109, 53), edge)
    ga.ell(d, (5, 4, 107, 51), rgba('4f301b'))
    ga.ell(d, (7, 6, 105, 49), rgba('8e6035'))
    ga.ell(d, (9, 7, 103, 48), cut_l)
    ga.ell(d, (12, 9, 100, 47), cut)
    ga.ell(d, (15, 11, 97, 46), cut_l)
    # growth rings
    for cx, cy, rx, ry, col, wd in [(56, 28.5, 40, 17.2, cut_d, 1.0), (56.3, 28.1, 36.5, 15.4, cut_h, .85),
                                    (55.8, 28.7, 32.8, 13.5, cut_d, .95), (56.1, 28.2, 28.5, 11.6, cut_hh, .8),
                                    (56, 28.6, 24, 9.6, rgba('8b5c32'), 1.0), (55.8, 28.0, 19.7, 7.8, cut_hh, .8),
                                    (56, 28.5, 15.2, 5.9, rgba('87582e'), .9), (56, 28, 10.6, 4.2, cut_hh, .8),
                                    (56, 28.4, 6.2, 2.5, cut_d, .9)]:
        ga.ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), None, col, wd)
    ga.ell(d, (53.6, 26.8, 58.4, 30), rgba('6c4625'), None)
    for pts, wd in [([(54, 27), (39, 17), (27, 15), (18, 13)], .95),
                    ([(58, 26), (72, 15), (85, 13), (92, 12)], .9),
                    ([(59, 30), (78, 35), (91, 37), (98, 38)], 1.0),
                    ([(53, 30), (38, 37), (25, 41)], .9),
                    ([(55, 32), (49, 41), (47, 45)], .7),
                    ([(60, 24), (68, 24), (72, 21)], .6)]:
        ga.line(d, pts, rgba('58371f'), wd)
        ga.line(d, [(x + .65, y + .4) for x, y in pts], rgba('f8dea0'), .4)
    ga.line(d, [(11, 20), (26, 10), (47, 6), (65, 5)], rgba('ffe9b6'), .72)
    ga.line(d, [(75, 7), (89, 11), (99, 19)], rgba('ddae73'), .65)
    ga.line(d, [(14, 39), (30, 46), (55, 49), (79, 47), (96, 40), (102, 33)], rgba('3e2618'), 1.15)
    # crisp bark lip under the bright cut rim
    ga.line(d, [(12, 34), (18, 41), (31, 47), (55, 49), (78, 47), (96, 40), (102, 33)], rgba('352115'), .95)
    ga.line(d, [(15, 48), (21, 54), (24, 66)], rgba('3a2416'), .75)
    return finish(img, W, H, 'log_stand', colors=68)


def draw_log_lying():
    W, H = 164, 80
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    edge = rgba('1d130e'); bark_d = rgba('382316'); bark = rgba('604122'); bark_m = rgba('80532e')
    bark_l = rgba('a66e3c'); bark_h = rgba('cb9255'); bark_hh = rgba('e8b16b')
    cut_d = rgba('8f5f35'); cut = rgba('c59357'); cut_l = rgba('e0b276'); cut_h = rgba('f4d092'); cut_hh = rgba('ffebb7')
    # contact shadow under the log
    ga.ell(d, (14, 61, 158, 79), (15, 18, 9, 135))
    # cylinder silhouette
    ga.poly(d, [(33, 10), (51, 6), (112, 6), (141, 10), (156, 21), (160, 38), (157, 56),
                (144, 67), (119, 71), (57, 70), (39, 64), (26, 53), (24, 36), (25, 24)], edge)
    # body tones: upper sunlight, middle, underside shadow
    ga.poly(d, [(36, 14), (52, 10), (112, 10), (139, 14), (149, 24), (142, 30), (111, 27),
                (52, 27), (34, 31), (29, 24)], bark_h)
    ga.poly(d, [(31, 30), (53, 28), (112, 28), (143, 30), (151, 40), (147, 55), (125, 63),
                (57, 63), (37, 58), (27, 46), (27, 35)], bark_m)
    ga.poly(d, [(31, 49), (53, 56), (111, 59), (147, 53), (143, 63), (118, 68), (58, 68),
                (37, 62), (26, 50)], bark_d)
    ga.poly(d, [(38, 56), (56, 61), (111, 63), (139, 59), (127, 67), (108, 69), (60, 68)], rgba('2e1d13'))
    # long sunlit ridge across the top
    ga.line(d, [(47, 15), (82, 13), (119, 14), (140, 19)], bark_hh, 1.2)
    ga.line(d, [(38, 20), (65, 18), (102, 18), (129, 21)], rgba('efc17c'), .7)
    # horizontal wavy bark furrows
    for y, x0, x1, col, wd, sw in [(25, 35, 149, rgba('6d4828'), 1.2, .9), (33, 29, 151, rgba('4b2d19'), 1.45, 1.0),
                                    (42, 28, 151, rgba('3a2416'), 1.7, 1.15), (51, 30, 147, rgba('332014'), 1.7, 1.0),
                                    (58, 36, 139, rgba('291a10'), 1.5, .85)]:
        pts = [(x0 + (x1 - x0) * k / 12, y + math.sin(k * .9 + y * .3) * sw) for k in range(13)]
        ga.line(d, pts, col, wd)
    for y, x0, x1, col, wd in [(21, 52, 124, rgba('d19758'), .65), (37, 50, 141, rgba('bd834b'), .75),
                               (46, 49, 143, rgba('a06a3d'), .65), (54, 65, 131, rgba('9d683b'), .55)]:
        pts = [(x0 + (x1 - x0) * k / 11, y + math.sin(k * .85 + y * .4) * .8) for k in range(12)]
        ga.line(d, pts, col, wd)
    # bark plates, knots
    for x, y, rx, ry, col in [(53, 35, 6.5, 2.1, bark_d), (80, 24, 5.5, 1.7, rgba('684526')),
                               (103, 49, 7.2, 2.2, rgba('291a11')), (129, 38, 6.0, 2.0, rgba('3b2416')),
                               (119, 22, 4.2, 1.5, rgba('53331c')), (65, 56, 5.2, 1.7, rgba('2d1c11'))]:
        ga.ell(d, (x - rx, y - ry, x + rx, y + ry), col)
        ga.line(d, [(x - rx * .7, y - ry * .45), (x + rx * .15, y - ry * .8)], bark_h, .45)
    ga.ell(d, (77, 39, 92, 53), rgba('2b1a11'), None)
    ga.ell(d, (80, 41, 90, 51), None, rgba('7c522c'), 1.05)
    ga.ell(d, (83, 43, 88, 49), None, rgba('b1804a'), .8)
    ga.ell(d, (84.5, 45, 87, 47), rgba('291a11'), None)
    # radial crack / small wound near the end
    ga.line(d, [(35, 27), (41, 31), (44, 39), (42, 47)], rgba('2d1a11'), 1.0)
    # left cut face: vertical ellipse with growth rings
    ga.ell(d, (3, 5, 55, 72), edge)
    ga.ell(d, (5, 7, 53, 70), rgba('604020'))
    ga.ell(d, (7, 9, 51, 68), cut_l)
    ga.ell(d, (10, 11, 48, 66), cut)
    ga.ell(d, (13, 14, 45, 63), cut_l)
    for cx, cy, rx, ry, col, wd in [(29, 38.5, 16.5, 23, cut_d, 1.05), (29.2, 38.2, 14.5, 20.8, cut_hh, .8),
                                    (28.8, 38.3, 12.4, 18.2, cut_d, .95), (29, 38.7, 10.3, 15.6, cut_h, .8),
                                    (29, 38.5, 8.1, 12.8, rgba('8c5d33'), .95), (29, 38.2, 6.1, 10.0, cut_hh, .8),
                                    (28.8, 38.5, 4.1, 7.2, cut_d, .9), (29, 38.3, 2.3, 4.4, cut_h, .75)]:
        ga.ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), None, col, wd)
    ga.ell(d, (27.3, 36.5, 30.6, 40.6), rgba('75502d'), None)
    for pts, wd in [([(29, 38), (18, 24), (12, 20)], .75), ([(30, 36), (38, 22), (44, 16)], .85),
                    ([(31, 39), (41, 47), (47, 55)], .8), ([(29, 40), (21, 53), (15, 58)], .85)]:
        ga.line(d, pts, rgba('57361e'), wd)
        ga.line(d, [(x + .6, y + .4) for x, y in pts], rgba('fae4a9'), .38)
    ga.line(d, [(11, 24), (14, 15), (23, 9)], rgba('ffe8ad'), .68)
    ga.line(d, [(8, 47), (12, 60), (22, 67), (36, 71)], rgba('3e2718'), 1.05)
    # right end: rounded bark closure with a dark edge
    ga.line(d, [(149, 22), (156, 34), (155, 53)], rgba('2b1b12'), .95)
    ga.line(d, [(151, 24), (157, 35), (155, 51)], rgba('8d6038'), .55)
    return finish(img, W, H, 'log_lying', colors=68)


def _handle_center(y):
    return 131.5 + (352 - y) * 0.079


def draw_axe():
    W, H = 240, 360
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    edge = rgba('1c1310'); wood_d = rgba('422716'); wood = rgba('754825'); wood_l = rgba('9b6839')
    wood_h = rgba('c18b50'); wood_hh = rgba('e0ac6a')
    # ----- haft silhouette
    ys = [34, 55, 80, 110, 145, 180, 220, 260, 300, 334, 358]
    half = lambda y: 7.6 + max(0, (y - 200)) * 0.018
    left = [(_handle_center(y) - half(y), y) for y in ys]
    right = [(_handle_center(y) + half(y), y) for y in ys][::-1]
    ga.poly(d, left + right, edge)
    ys2 = [39, 59, 84, 114, 149, 184, 224, 263, 303, 337, 355]
    left2 = [(_handle_center(y) - half(y) + 1.6, y) for y in ys2]
    right2 = [(_handle_center(y) + half(y) - 1.6, y) for y in ys2][::-1]
    ga.poly(d, left2 + right2, wood)
    # lit left face + mid + cool shaded right
    lit_l = [(_handle_center(y) - half(y) + 2.3, y) for y in ys2]
    lit_r = [(_handle_center(y) - half(y) * 0.14, y) for y in ys2][::-1]
    ga.poly(d, lit_l + lit_r, wood_l)
    hi_l = [(_handle_center(y) - half(y) + 3.3, y) for y in ys2[1:]]
    hi_r = [(_handle_center(y) - half(y) * 0.40, y) for y in ys2[1:]][::-1]
    ga.poly(d, hi_l + hi_r, wood_h)
    # thin sun glint running along the upper haft
    pts = [(_handle_center(y) - half(y) * .64, y) for y in range(55, 240, 5)]
    ga.line(d, pts, wood_hh, .65)
    sh_l = [(_handle_center(y) + half(y) * .50, y) for y in ys2]
    sh_r = [(_handle_center(y) + half(y) - 2.0, y) for y in ys2][::-1]
    ga.poly(d, sh_l + sh_r, rgba('54321c'))
    ga.line(d, [(_handle_center(y) + half(y) - 1.2, y) for y in ys2], rgba('2c1a10'), .7)
    # wood grain
    for k, u in enumerate([-.22, .12, .38, .65]):
        pts = []
        for y in range(44, 255, 7):
            pts.append((_handle_center(y) + half(y) * (u + math.sin(y * .065 + k) * .08), y))
        ga.line(d, pts, rgba('935d33') if k < 2 else rgba('5a351e'), .55)
    # lovely knots in the haft below the head
    for cy, rx, ry in [(158, 2.8, 4.2), (208, 2.3, 3.4)]:
        cx = _handle_center(cy) - 1.2
        ga.ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), None, rgba('6c4323'), .75)
        ga.ell(d, (cx - rx * .45, cy - ry * .45, cx + rx * .45, cy + ry * .45), rgba('5a361d'), None)
    # ----- leather grip wrap
    for y in range(250, 326, 6):
        cx = _handle_center(y)
        w = half(y) + 1.2
        ga.poly(d, [(cx - w, y), (cx + w, y - 2.0), (cx + w + .8, y + 4.3), (cx - w - .8, y + 6.3)],
                rgba('3e2517'), None)
        ga.line(d, [(cx - w + .8, y + 1), (cx + w - 1.3, y - 1.0)], rgba('865a38'), .65)
        ga.line(d, [(cx - w + .5, y + 4.3), (cx + w - 1.0, y + 2.4)], rgba('613d25'), .55)
    # ----- forged head
    head_edge = rgba('17232b'); steel_dark = rgba('344b58'); steel = rgba('6c858f'); steel_m = rgba('849ca6')
    steel_l = rgba('afc1c8'); steel_h = rgba('dbe7e8'); steel_hh = rgba('f1f8f4')
    outline = [(155, 22), (176, 26), (191, 37), (197, 54), (195, 73), (188, 90), (175, 101),
               (162, 107), (153, 127), (137, 141), (113, 149), (88, 151), (62, 144), (39, 131),
               (21, 112), (10, 91), (5, 70), (7, 52), (19, 36), (38, 26), (63, 19), (94, 16), (124, 17)]
    ga.poly(d, outline, steel_dark, head_edge)
    ga.line(d, outline + [outline[0]], head_edge, 1.25)
    # main face plane
    main = [(32, 34), (62, 24), (95, 21), (125, 22), (156, 27), (177, 31), (188, 40),
            (190, 55), (185, 75), (176, 89), (160, 97), (144, 112), (128, 131), (109, 141),
            (87, 143), (65, 137), (44, 124), (27, 107), (17, 87), (12, 69), (15, 52)]
    ga.poly(d, main, steel)
    # broad bright top-left plane: polished bevel catching the sky
    top = [(12, 67), (16, 51), (28, 36), (48, 27), (72, 21), (101, 19), (127, 20), (154, 25),
           (170, 29), (158, 43), (140, 42), (116, 38), (91, 39), (67, 46), (48, 57), (36, 76),
           (34, 99), (28, 86), (20, 98), (15, 79)]
    ga.poly(d, top, steel_l)
    ga.poly(d, [(14, 62), (21, 46), (35, 32), (55, 24), (77, 19), (98, 18), (111, 19), (90, 25),
                (67, 33), (46, 45), (32, 62), (25, 81), (19, 82)], steel_h)
    ga.line(d, [(16, 59), (27, 40), (49, 29), (76, 22), (105, 19), (129, 21)], steel_hh, .9)
    # secondary broad facet sweeping into the beard
    ga.poly(d, [(35, 77), (48, 58), (68, 47), (93, 41), (117, 42), (112, 62), (91, 77), (69, 98),
                (52, 118), (41, 111), (31, 95)], (134, 157, 167, 255))
    ga.line(d, [(38, 78), (58, 55), (84, 46), (110, 43)], steel_h, .75)
    ga.line(d, [(52, 78), (75, 60), (96, 53)], (214, 229, 231, 255), .55)
    # deep shadow planes along the lower beard and right cheek
    low = [(39, 113), (52, 119), (69, 99), (91, 78), (113, 62), (117, 44), (142, 47), (158, 47),
           (151, 64), (145, 91), (154, 109), (138, 131), (113, 142), (87, 144), (63, 139), (45, 124)]
    ga.poly(d, low, steel_dark)
    ga.poly(d, [(136, 65), (151, 63), (146, 90), (153, 109), (137, 129), (112, 141), (123, 121),
                (129, 100), (125, 81)], rgba('253945'))
    ga.poly(d, [(41, 121), (53, 125), (66, 139), (88, 145), (112, 143), (101, 136), (77, 132),
                (59, 121), (49, 112)], rgba('21333d'))
    # rough hammered facets and scratches on the broad bright plane
    for pts, wd, col in [([(38, 62), (54, 45), (76, 34)], .65, steel_hh), ([(49, 73), (65, 54), (88, 46)], .5, (211, 226, 230, 255)),
                          ([(70, 59), (88, 49), (109, 47)], .55, steel_h), ([(26, 72), (27, 85)], .5, (206, 224, 229, 255)),
                          ([(27, 92), (38, 104)], .55, (223, 237, 238, 255)), ([(57, 105), (64, 96), (75, 89)], .55, (169, 191, 200, 255)),
                          ([(85, 64), (99, 59)], .6, (206, 222, 226, 255)), ([(118, 38), (136, 39)], .5, (226, 241, 241, 255)),
                          ([(155, 50), (175, 45)], .55, (167, 188, 198, 255))]:
        ga.line(d, pts, col, wd)
    # tiny nicks along the cutting edge
    for yy, dx in [(55, 3.0), (86, 2.2), (111, 2.8)]:
        # notches are drawn as tiny inward dark triangles
        x = 16 - (yy - 52) * .21
        ga.poly(d, [(x - 1.0, yy), (x + dx, yy + 1.4), (x - .3, yy + 3.4)], rgba('273a45'))
    # cutting edge: almost white arc, thick at top and tapering into the beard
    edge_pts = [(17, 38), (9, 52), (4, 68), (5, 83), (11, 98), (21, 112), (37, 131), (62, 145),
                (88, 151), (111, 149)]
    ga.line(d, edge_pts, (224, 239, 238, 255), 1.45)
    ga.line(d, [(18, 39), (11, 53), (6, 68), (6.5, 83), (12.2, 96), (21.5, 108)], steel_hh, .62)
    ga.line(d, [(27, 120), (45, 134), (68, 145), (90, 149)], steel_m, .65)
    # rivets / eye reinforcement
    for cx, cy in [(177, 54), (178, 83), (152, 101)]:
        ga.ell(d, (cx - 2.6, cy - 2.6, cx + 2.6, cy + 2.6), rgba('22333d'), None)
        ga.ell(d, (cx - 1.5, cy - 1.8, cx + 1.2, cy + 1.1), rgba('a3b9c2'), None)
    # eye: oval socket with raised rim and a sliver of haft/wedge visible
    ga.ell(d, (143, 42, 181, 112), rgba('21333d'), None)
    ga.ell(d, (147, 46, 177, 108), None, rgba('9eb4bd'), 1.0)
    ga.ell(d, (151, 52, 173, 103), rgba('16242b'), None)
    ga.ell(d, (154.5, 55.5, 169.5, 99.5), rgba('80603d'), None)
    ga.ell(d, (157, 58, 167, 98), rgba('27241d'), None)
    ga.line(d, [(157, 61), (158, 80), (158, 96)], rgba('d0a467'), .55)
    ga.line(d, [(166, 64), (165, 86), (165, 95)], rgba('bf8f55'), .45)
    # poll highlight and a couple of warm forge reflections near the blade heel
    ga.line(d, [(157, 27), (178, 31), (191, 42), (194, 57)], rgba('bfd2d7'), .7)
    ga.line(d, [(180, 92), (169, 101), (157, 106)], rgba('84a0ac'), .7)
    ga.line(d, [(72, 122), (83, 126), (92, 126)], (203, 149, 93, 120), .55)
    return finish(img, W, H, 'axe', colors=72)


def draw_hand_layer():
    W, H = 240, 360
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    edge = rgba('2c1d17'); skin_d = rgba('804d3d'); skin = rgba('bc7859'); skin_m = rgba('d8956e')
    skin_l = rgba('ecb18a'); skin_h = rgba('fbd5ac')
    linen_d = rgba('9b8d71'); linen = rgba('c7b697'); linen_l = rgba('e4d5b4'); linen_h = rgba('f5e9c9')
    blue_d = rgba('153950'); blue = rgba('255b78'); blue_l = rgba('4b91a7'); blue_h = rgba('8bc3c9')
    # ----- linen sleeve with folded planes (enters from the bottom-right corner)
    sleeve = [(139, 306), (156, 299), (181, 303), (210, 319), (240, 345), (240, 360), (171, 360),
              (145, 345), (128, 328), (130, 315)]
    ga.poly(d, sleeve, edge)
    sl = [(141, 309), (157, 303), (178, 307), (207, 323), (235, 348), (238, 358), (173, 358),
          (148, 344), (132, 327), (133, 316)]
    ga.poly(d, sl, linen)
    ga.poly(d, [(142, 310), (156, 304), (173, 307), (167, 322), (152, 328), (136, 324)], linen_h)
    ga.poly(d, [(159, 326), (175, 308), (190, 310), (185, 328), (170, 339)], linen_l)
    ga.poly(d, [(188, 324), (208, 328), (236, 351), (236, 358), (208, 356), (188, 339)], linen_d)
    # linen weave: a handful of tiny strokes along the folds
    for pts, c in [([(146, 316), (158, 311), (170, 312)], (251, 240, 210, 255)),
                   ([(154, 333), (165, 324), (172, 317)], (156, 140, 109, 255)),
                   ([(175, 332), (187, 321), (196, 318)], (244, 230, 197, 255)),
                   ([(193, 341), (204, 336), (217, 346)], (132, 121, 97, 255)),
                   ([(198, 322), (215, 331)], (246, 235, 209, 255)),
                   ([(161, 348), (180, 351), (199, 357)], (116, 105, 84, 255))]:
        ga.line(d, pts, c, .7)
    # blue embroidered cuff, like the shutters and window carvings of the izba
    cuff = [(139, 305), (156, 299), (180, 302), (186, 313), (174, 326), (155, 335), (137, 330), (131, 319)]
    ga.poly(d, cuff, blue_d, edge)
    ga.poly(d, [(141, 308), (156, 303), (176, 306), (181, 313), (171, 323), (154, 330), (139, 326), (134, 319)], blue)
    ga.poly(d, [(140, 313), (152, 319), (155, 326), (148, 328), (138, 323), (133, 319)], blue_l)
    ga.line(d, [(139, 308), (156, 303), (172, 305)], blue_l, .65)
    # folk ornament: alternating diamonds and small crosses
    for k, (x, y) in enumerate([(144, 314), (153, 309), (162, 307), (171, 311), (165, 317), (155, 322), (146, 323)]):
        c = blue_h if k % 2 == 0 else (221, 195, 139, 255)
        ga.poly(d, [(x - 1.8, y), (x, y - 2.1), (x + 1.8, y), (x, y + 2.1)], c)
        if k % 3 == 0:
            ga.ell(d, (x - .6, y - .6, x + .6, y + .6), blue_d)
    ga.line(d, [(146, 327), (156, 332), (170, 322)], (19, 54, 72, 255), .8)
    # ----- wrist
    ga.poly(d, [(144, 294), (165, 289), (181, 302), (172, 321), (156, 327), (133, 319), (133, 307)], edge)
    ga.poly(d, [(146, 296), (163, 292), (176, 302), (168, 317), (155, 322), (136, 316), (136, 309)], skin_d)
    ga.poly(d, [(147, 295), (162, 293), (174, 301), (167, 309), (150, 313), (138, 309)], skin)
    # ----- palm / back of the hand
    ga.ell(d, (135, 257, 181, 303), skin_d, edge, 1.1)
    ga.ell(d, (137, 258, 176, 299), skin, None)
    ga.ell(d, (143, 260, 174, 287), skin_m, None)
    # four curled fingers wrapped across the haft, back to front
    fingers = [(128, 245, 174, 264, -0.06), (124, 262, 173, 282, -0.03), (125, 279, 173, 300, 0.015),
               (131, 296, 172, 315, 0.06)]
    for i, (x0, y0, x1, y1, tilt) in enumerate(fingers):
        # rotated-ish capsule approximated with ellipses + rectangles
        ga.ell(d, (x0, y0, x1, y1), skin_d, edge, .9)
        ga.ell(d, (x0 + 1.5, y0 + 1.2, x1 - 1.4, y1 - 1.2), skin if i != 0 else skin_m, None)
        ga.ell(d, (x0 + 5, y0 + 2.0, x0 + 31, y1 - 2.4), skin_l if i < 3 else skin_m, None)
        # little shadow where the finger turns around the haft
        ga.line(d, [(x0 + 8, y1 - 4.2), (x0 + 30, y1 - 4.0), (x1 - 7, y1 - 6.0)], skin_d, .55)
        # knuckles on the right (back of the hand)
        ga.line(d, [(146, y0 + 7), (152, y0 + 5.3), (157, y0 + 6.4)], skin_h, .75)
        ga.line(d, [(146, y0 + 12), (151, y0 + 13.1)], (141, 88, 65, 255), .55)
    # thumb: rises diagonally across the lowest/front fingers
    ga.poly(d, [(147, 271), (151, 257), (163, 250), (176, 252), (183, 261), (177, 271), (163, 282), (150, 280)], skin_d)
    ga.line(d, [(147, 271), (151, 257), (163, 250), (176, 252), (183, 261), (177, 271), (163, 282), (150, 280),
                (147, 271)], edge, 1.15)
    ga.poly(d, [(150, 268), (153, 258), (163, 253), (173, 255), (178, 262), (173, 268), (162, 276), (152, 275)], skin_m)
    ga.line(d, [(154, 260), (163, 255.5), (171, 257.3)], skin_h, .75)
    ga.line(d, [(159, 268), (167, 262)], skin_l, .6)
    # thumb nail
    ga.ell(d, (151, 255, 161, 264), skin_h, None)
    ga.ell(d, (152.4, 256.2, 159.8, 262.6), skin_l, (177, 120, 92, 255), .45)
    # knuckle folds + wrist crease
    for pts in [[(141, 252), (145, 254)], [(139, 269), (144, 271)], [(141, 287), (145, 288)],
                [(137, 304), (149, 309), (159, 306)]]:
        ga.line(d, pts, skin_d, .55)
    # sleeve overlap at wrist so the cuff sits above the palm edge
    ga.poly(d, [(127, 317), (134, 307), (148, 308), (155, 329), (148, 342), (127, 331)], linen_l)
    ga.line(d, [(131, 314), (140, 313), (147, 321)], linen_h, .7)
    return finish(img, W, H, 'hand', colors=64)


def _panel(draw, box, fill_top='#3d2a1e', fill_bot='#281a13', rim='#9d6c3d', cut=4, shadow=True):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # stepped/cut pixel corner polygon
    def poly_for(inset):
        c = max(1, cut - inset)
        return [(x0 + inset + c, y0 + inset), (x1 - inset - c, y0 + inset), (x1 - inset, y0 + inset + c),
                (x1 - inset, y1 - inset - c), (x1 - inset - c, y1 - inset), (x0 + inset + c, y1 - inset),
                (x0 + inset, y1 - inset - c), (x0 + inset, y0 + inset + c)]
    if shadow:
        sp = poly_for(0)
        draw.polygon([(x + 3, y + 3) for x, y in sp], fill=(7, 9, 8, 150))
    draw.polygon(poly_for(0), fill=rgba('17100c'))
    draw.polygon(poly_for(1), fill=rgba('9a6538'))
    draw.polygon(poly_for(2), fill=rgba(fill_top))
    draw.polygon(poly_for(3), fill=rgba(fill_bot))
    # bevelled top light / bottom shadow
    draw.line([(x0 + cut + 3, y0 + 3), (x1 - cut - 3, y0 + 3)], fill=rgba('d49a59'), width=1)
    draw.line([(x0 + cut + 3, y1 - 4), (x1 - cut - 3, y1 - 4)], fill=rgba('1a110d'), width=1)
    # subtle horizontal grain inside the plank
    for i, yy in enumerate(range(y0 + 9, y1 - 7, 9)):
        if (i + x0) % 3 == 0:
            xx = x0 + 12 + (i * 37 + x0 * 3) % max(10, w - 70)
            draw.line([(xx, yy), (min(x1 - 12, xx + 24 + (i * 11) % 42), yy)], fill=rgba('4e3423'), width=1)
    # riveted corners
    for cx, cy in [(x0 + 7, y0 + 7), (x1 - 8, y0 + 7), (x0 + 7, y1 - 8), (x1 - 8, y1 - 8)]:
        draw.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=rgba('1c130e'))
        draw.point((cx, cy), fill=rgba('e6b571'))
        draw.point((cx - 1, cy - 1), fill=rgba('f8d797'))
        draw.point((cx + 1, cy), fill=rgba('916437'))


def _text(d, xy, s, size, fill='#f6e5bc', anchor='la', shadow=True, stroke=0):
    font = ImageFont.truetype(FONT, size)
    x, y = xy
    if shadow:
        d.text((x + max(1, size // 10), y + max(1, size // 10)), s, font=font, fill=(15, 10, 9, 230), anchor=anchor,
               stroke_width=stroke, stroke_fill=(15, 10, 9, 230))
    d.text((x, y), s, font=font, fill=rgba(fill), anchor=anchor, stroke_width=stroke)


def _coin(d, cx, cy, r=16):
    # chunky pixel coin: dark edge, warm gold face, a diagonal glint
    d.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill=rgba('2b1b10'))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba('8b5a23'))
    d.ellipse((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), fill=rgba('e0a63d'))
    d.ellipse((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), fill=rgba('f6cb63'))
    d.ellipse((cx - r + 6, cy - r + 5, cx + r - 6, cy + r - 7), fill=rgba('ffe595'))
    d.ellipse((cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7), fill=rgba('ecc05b'))
    # little embossed leaf / currency mark
    d.line([(cx, cy - 7), (cx, cy + 5)], fill=rgba('9b6a25'), width=2)
    d.line([(cx - 4, cy), (cx + 4, cy)], fill=rgba('9b6a25'), width=2)
    d.point((cx - 7, cy - 7), fill=rgba('fff0ba'))
    d.point((cx + 7, cy + 7), fill=rgba('d39d41'))


def _leaf_icon(d, cx, cy):
    # tilted green leaf with a gold midrib
    pts = [(cx - 12, cy + 9), (cx - 10, cy), (cx - 3, cy - 9), (cx + 8, cy - 12), (cx + 12, cy - 5),
           (cx + 9, cy + 5), (cx + 1, cy + 11)]
    d.polygon(pts, fill=rgba('1a2b1f'))
    pts2 = [(cx - 9, cy + 7), (cx - 8, cy + 1), (cx - 2, cy - 6), (cx + 7, cy - 9), (cx + 9, cy - 4),
            (cx + 7, cy + 3), (cx, cy + 8)]
    d.polygon(pts2, fill=rgba('7da448'))
    d.polygon([(cx - 7, cy + 4), (cx - 4, cy - 3), (cx + 2, cy - 7), (cx + 6, cy - 7), (cx + 1, cy - 1), (cx - 2, cy + 4)], fill=rgba('b9cf6d'))
    d.line([(cx - 6, cy + 6), (cx + 6, cy - 7)], fill=rgba('e4c069'), width=1)
    d.line([(cx - 1, cy), (cx + 2, cy - 1)], fill=rgba('577335'), width=1)


def _bar(d, box, frac, c_fill, c_hi):
    x0, y0, x1, y1 = box
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=rgba('130d0a'))
    d.rectangle(box, fill=rgba('2a2118'))
    d.line((x0, y0, x1, y0), fill=rgba('0f0b08'))
    fw = int((x1 - x0) * max(0.0, min(1.0, frac)))
    if fw > 0:
        d.rectangle((x0, y0, x0 + fw, y1), fill=rgba(c_fill))
        d.line((x0, y0, x0 + fw, y0), fill=rgba(c_hi))


def build_ui(clean):
    ov = Image.new('RGBA', (1280, 540), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # ----- top-left status plaque
    _panel(d, (16, 14, 414, 126), fill_top='#3b281d', fill_bot='#261811')
    _coin(d, 42, 42, 16)
    _text(d, (68, 30), '134', 24, '#ffd470')
    _leaf_icon(d, 180, 43)
    _text(d, (204, 32), '35/85', 16, '#f4ddb2')
    _text(d, (322, 36), 'УР.8', 8, '#f2c46e')
    _text(d, (32, 70), 'СМЕНА 7', 8, '#d2b581')
    _text(d, (173, 70), 'ПОЛЕНЬЯ 6/10', 8, '#d2b581')
    _bar(d, (33, 94, 394, 106), 0.42, '#5d7e45', '#b1c977')

    # ----- top-right control reminder
    _panel(d, (985, 14, 1264, 104), fill_top='#3a291d', fill_bot='#261912')
    _text(d, (1003, 28), 'ЛКМ: ВЗЯТЬ ПОЛЕНО', 8, '#f4e3be')
    _text(d, (1003, 45), 'НА ПНЕ: ВВЕРХ — ЗАМАХ,', 8, '#f4e3be')
    _text(d, (1003, 62), 'ВНИЗ — УДАР.', 8, '#f4e3be')
    d.line((1003, 80, 1248, 80), fill=rgba('513a26'))
    _text(d, (1003, 86), 'СИЛА = СКОРОСТЬ', 8, '#f2c46e')

    # ----- log HP tag above the stump
    _panel(d, (522, 16, 792, 78), fill_top='#2b3b30', fill_bot='#1e2b22', rim='#6f9465')
    _leaf_icon(d, 550, 42)
    _text(d, (576, 30), 'СОСНА  3 HP', 8, '#f3e3ba')
    _bar(d, (541, 58, 774, 68), 1.0, '#b9853d', '#ffd38a')

    # ----- bottom action tabs
    for i, (label, hot) in enumerate([('ТОПОР', 'B'), ('НАВЫКИ', 'N'), ('ПОМОЩЬ', 'H')]):
        x0 = 24 + i * 182
        _panel(d, (x0, 480, x0 + 170, 524), fill_top='#5c402a', fill_bot='#39261b', rim='#ac7a45', cut=4)
        _text(d, (x0 + 17, 491), label, 16, '#f6e4bb')
        # little keycap
        d.rectangle((x0 + 136, 489, x0 + 159, 515), fill=rgba('1b130e'))
        d.rectangle((x0 + 138, 491, x0 + 157, 513), fill=rgba('2e2119'))
        _text(d, (x0 + 147, 494), hot, 16, '#f2c56c', anchor='ma')
    _panel(d, (1134, 480, 1264, 524), fill_top='#533a27', fill_bot='#342319', rim='#a57744', cut=4)
    _text(d, (1199, 493), 'МЕНЮ', 16, '#f6e4bb', anchor='ma')

    out = clean.convert('RGBA')
    out.alpha_composite(ov)
    return out.convert('RGB'), ov


def build_meadow_decor():
    """Crisp 1px foreground flowers, grass tufts and fresh wood chips."""
    ov = Image.new('RGBA', (1280, 540), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    rnd = random.Random(1706)
    stems = ['#3d5f2c', '#547a38', '#709346']
    blue_d = ['#3d5684', '#5475a7', '#7598c9']; blue_l = ['#9bb9de', '#bfd3eb']
    white = ['#d0cbb1', '#ebe5cc', '#fffae2']; gold = ['#b7832e', '#e5b246', '#ffdc73']

    def blade(x, y, h, lean, c):
        pts = [(x, y), (x + int(lean * .45), y - int(h * .58)), (x + lean, y - h)]
        d.line(pts, fill=rgba(c), width=1)

    def flower_blue(x, y, s=1):
        stemh = rnd.randint(22, 39)
        basey = min(538, y + stemh)
        d.line([(x, y), (x - 2, y + stemh // 2), (x, basey)], fill=rgba(stems[0]), width=1)
        d.line([(x + 1, y + 6), (x + 1, basey)], fill=rgba(stems[1]), width=1)
        for lx, ly, lw in [(x - 6, y + stemh * .55, 6), (x + 4, y + stemh * .40, 5), (x - 5, y + stemh * .80, 5)]:
            d.polygon([(lx, ly), (lx + lw, ly - 3), (lx + lw + 2, ly - 1), (lx + 2, ly + 2)], fill=rgba(stems[rnd.randrange(3)]))
        # jagged cornflower petals: alternating dark blue outer, mid, pale highlights
        petal = [(x, y - 5), (x + 4, y - 6), (x + 8, y - 2), (x + 6, y + 2), (x + 7, y + 5),
                 (x + 3, y + 4), (x, y + 7), (x - 4, y + 4), (x - 7, y + 5), (x - 6, y + 1),
                 (x - 8, y - 2), (x - 4, y - 6)]
        d.polygon(petal, fill=rgba(blue_d[0]))
        d.polygon([(x - 1, y - 5), (x + 4, y - 5), (x + 6, y - 1), (x + 3, y + 2), (x, y + 4), (x - 4, y + 2), (x - 6, y - 1)], fill=rgba(blue_d[1]))
        d.line([(x - 3, y - 4), (x + 2, y - 4)], fill=rgba(blue_l[0]), width=1)
        d.line([(x - 5, y), (x - 2, y - 1)], fill=rgba(blue_l[1]), width=1)
        d.rectangle((x - 1, y - 2, x + 1, y + 1), fill=rgba(blue_d[0]))
        d.line([(x - 1, y), (x + 1, y)], fill=rgba('#e6c050'), width=1)
        d.line([(x, y - 1), (x, y + 1)], fill=rgba('#f6da77'), width=1)

    def flower_white(x, y):
        stemh = rnd.randint(18, 31); basey = min(538, y + stemh)
        d.line([(x, y), (x + rnd.choice([-1, 0, 1]), basey)], fill=rgba(stems[1]), width=1)
        d.line([(x - 1, y + 8), (x + 1, y + stemh - 1)], fill=rgba(stems[2]), width=1)
        for lx, ly, lw in [(x - 5, y + 15, 5), (x + 2, y + 20, 5)]:
            d.polygon([(lx, ly), (lx + lw, ly - 2), (lx + lw + 1, ly), (lx + 1, ly + 2)], fill=rgba(stems[0]))
        for dx, dy, r in [(0, -4, 3), (4, 0, 3), (0, 4, 3), (-4, 0, 3), (3, -3, 2), (-3, -3, 2), (3, 3, 2), (-3, 3, 2)]:
            c = white[rnd.randrange(3)]
            d.rectangle((x + dx - r + 1, y + dy - r // 2, x + dx + r - 1, y + dy + r // 2), fill=rgba(c))
        d.rectangle((x - 2, y - 2, x + 2, y + 2), fill=rgba(gold[0]))
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=rgba(gold[2]))
        d.point((x - 2, y - 2), fill=rgba(gold[1]))

    def flower_gold(x, y):
        stemh = rnd.randint(16, 28); basey = min(538, y + stemh)
        d.line([(x, y), (x + rnd.choice([-1, 0, 1]), basey)], fill=rgba(stems[1]), width=1)
        d.line([(x - 1, y), (x - 3, y - 2)], fill=rgba(gold[1]), width=1)
        d.rectangle((x - 3, y - 4, x + 3, y + 2), fill=rgba(gold[0]))
        d.rectangle((x - 2, y - 4, x + 2, y + 1), fill=rgba(gold[1]))
        d.rectangle((x - 1, y - 3, x + 1, y), fill=rgba(gold[2]))
        d.point((x - 1, y - 2), fill=rgba('#fff0a4'))

    # low grass fringe along the foreground, avoiding covering the central stump face
    for _ in range(240):
        x = rnd.randrange(0, 1280); y = rnd.randrange(506, 541)
        if 540 < y: continue
        if 466 < x < 760 and rnd.random() < .55: continue
        blade(x, y, rnd.randint(4, 13), rnd.randint(-4, 5), stems[rnd.randrange(3)])
    # flower clusters: left and right of the stump, plus the right-front meadow
    for x, y in [(571, 504), (552, 520), (587, 528), (760, 506), (775, 522), (745, 533),
                 (843, 500), (861, 515), (814, 521), (888, 530)]:
        if rnd.random() < .55: flower_blue(x, y)
        else: flower_white(x, y)
    for x, y in [(523, 525), (700, 520), (728, 530), (893, 492), (928, 526), (798, 491),
                 (604, 508), (848, 528), (789, 534)]:
        flower_gold(x, y)
    for x, y in [(598, 522), (724, 516), (824, 505), (872, 502)]:
        flower_white(x, y)
    # fresh pale wood chips scattered around the stump and the pile
    for _ in range(26):
        if rnd.random() < .45: x = rnd.randrange(475, 760)
        else: x = rnd.randrange(30, 500)
        y = rnd.randrange(492, 538)
        w = rnd.randrange(3, 8); h = rnd.randrange(1, 3)
        c = rnd.choice(['#d0a05c', '#e5bd7a', '#9f7441', '#f0cf91'])
        d.polygon([(x, y), (x + w, y - 2), (x + w + rnd.randrange(1, 4), y + h), (x + 1, y + h + 1)],
                  fill=rgba(c))
        d.line([(x, y), (x + 1, y + h + 1)], fill=rgba('#7e5c36'))
    return ov


if __name__ == '__main__':
    bg = build_background()
    stump = draw_stump()
    stand = draw_log_stand()
    lying = draw_log_lying()
    comp = bg.convert('RGBA')
    comp.alpha_composite(stump, (506, 308))
    comp.alpha_composite(stand, (548, 194))
    for sx, sy, flip in [(52, 432, False), (197, 432, False), (342, 432, False), (197, 372, True)]:
        lg = lying.transpose(Image.FLIP_LEFT_RIGHT) if flip else lying
        comp.alpha_composite(lg, (sx, sy))
    axe = draw_axe()
    hand = draw_hand_layer()
    comp.alpha_composite(axe, (925, 204))
    comp.alpha_composite(hand, (925, 204))
    comp.alpha_composite(build_meadow_decor())
    comp.save(os.path.join(OUT, '_props_test.png'))
    comp.convert('RGB').save(os.path.join(OUT, 'style_frame_v1_clean.png'))
    final, ui = build_ui(comp.convert('RGB'))
    final.save(os.path.join(OUT, 'style_frame_v1.png'))
    ui.save(os.path.join(OUT, 'ui_overlay_v1.png'))
    comp.convert('RGB').crop((160, 0, 1120, 540)).save(os.path.join(OUT, 'style_frame_v1_16x9_clean.png'))
    import json
    manifest = {
        'canvas': [1280, 540],
        'supported_scales': {'960x540': 1, '1920x1080': 2, '2560x1080': 2},
        'note': '21:9 style frame; 16:9 safe area is x=160..1120. All coordinates are 1x logical pixels.',
        'layers': {
            'background': {'file': '00_background.png', 'x': 0, 'y': 0, 'size': [1280, 540]},
            'stump': {'file': 'sprites/stump.png', 'x': 506, 'y': 308, 'size': [200, 200]},
            'log_stand': {'file': 'sprites/log_stand.png', 'x': 548, 'y': 194, 'size': [112, 172]},
            'log_lying_0': {'file': 'sprites/log_lying.png', 'x': 52, 'y': 432, 'flip': False},
            'log_lying_1': {'file': 'sprites/log_lying.png', 'x': 197, 'y': 432, 'flip': False},
            'log_lying_2': {'file': 'sprites/log_lying.png', 'x': 342, 'y': 432, 'flip': False},
            'log_lying_3': {'file': 'sprites/log_lying.png', 'x': 197, 'y': 372, 'flip': True},
            'axe': {'file': 'sprites/axe.png', 'x': 925, 'y': 204, 'size': [240, 360]},
            'hand': {'file': 'sprites/hand.png', 'x': 925, 'y': 204, 'size': [240, 360]},
            'ui_overlay': {'file': 'ui_overlay_v1.png', 'x': 0, 'y': 0}
        }
    }
    with open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print('style frame v1 saved')
