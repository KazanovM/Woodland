"""WOODLAND visual pass 3: HD pixel backdrop, separate sky objects, ambient actors.

Run after gen_art_v2.py:
    python tools/gen_ambient.py
Outputs go to Assets/Resources/Art (ambient sprites, background_hd.png) and
Assets/Resources/UI (sunset gradient, one star). The 480x270 background.png
remains as the low-res windowed fallback.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import gen_art_v2 as ga

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
ART = os.path.join(ROOT, 'Assets', 'Resources', 'Art')
UI = os.path.join(ROOT, 'Assets', 'Resources', 'UI')
PREV = os.path.join(ROOT, 'previews')
SS = ga.SS

random.seed(9182)


def save_preview(img, name, scale=4):
    img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST).save(os.path.join(PREV, name))


def crisp_finish(img, w, h, name, colors=28, alpha_cut=90, upscale=4):
    """Supersampled vector art -> crisp small pixel sprite."""
    small = img.resize((w, h), Image.Resampling.LANCZOS)
    arr = np.array(small)
    a = arr[:, :, 3]
    arr[:, :, 3] = np.where(a >= alpha_cut, 255, 0).astype(np.uint8)
    rgb = Image.fromarray(arr[:, :, :3]).quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                                   dither=Image.Dither.NONE).convert('RGB')
    out = rgb
    out.putalpha(Image.fromarray(arr[:, :, 3]))
    out.save(os.path.join(ART, name))
    save_preview(out, name, upscale)
    print('saved', name, out.size)


# ------------------------------------------------------------------ landscape
def _dilate(mask, n=1):
    m = mask.copy()
    for _ in range(n):
        e = m.copy()
        e[1:, :] |= m[:-1, :]; e[:-1, :] |= m[1:, :]
        e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
        m = e
    return m


def _cloud_components(a):
    r, g, b = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    mask = (mx > 135) & ((mx - mn) < 68)
    mask[170:, :] = False
    H, W = mask.shape
    seen = np.zeros((H, W), bool)
    comps = []
    for y in range(170):
        for x in range(W):
            if not (mask[y, x] and not seen[y, x]):
                continue
            st = [(y, x)]; seen[y, x] = True; coords = []
            while st:
                yy, xx = st.pop(); coords.append((yy, xx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < 170 and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; st.append((ny, nx))
            if len(coords) > 100:
                comps.append(coords)
    return comps


def build_landscape():
    ref = Image.open(os.path.join(HERE, 'reference_16x9.png')).convert('RGB')
    im = ref.resize((960, 540), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=75, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.10)
    base = im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    a = np.array(base).astype(np.int16)
    H, W, _ = a.shape
    comps = _cloud_components(a)
    print('cloud components:', [(len(c), min(x for y, x in c), min(y for y, x in c),
                                 max(x for y, x in c) + 1, max(y for y, x in c) + 1) for c in comps])
    # Every cloud becomes its own sprite. Its alpha includes a 2px halo so that at
    # the original position the recomposed sky is indistinguishable from the source.
    ed = np.zeros((H, W), bool)
    for i, coords in enumerate(comps):
        m = np.zeros((H, W), bool)
        for yy, xx in coords:
            m[yy, xx] = True
        dm = _dilate(m, 2)
        ed |= dm
        ys, xs = np.where(dm)
        x0, x1 = xs.min(), xs.max() + 1; y0, y1 = ys.min(), ys.max() + 1
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        rgba[:, :, :3] = a[y0:y1, x0:x1].astype(np.uint8)
        rgba[:, :, 3] = np.where(dm[y0:y1, x0:x1], 255, 0).astype(np.uint8)
        cloud = Image.fromarray(rgba, 'RGBA')
        cloud.save(os.path.join(ART, 'amb_cloud_%d.png' % i))
        save_preview(cloud, 'amb_cloud_%d.png' % i, 3)
        print('amb_cloud_%d at %d,%d size %dx%d center %.1f,%.1f' % (i, x0, y0, x1 - x0, y1 - y0,
              x0 + (x1 - x0) / 2, y0 + (y1 - y0) / 2))
    # Remove the baked clouds. Every row is rebuilt from the median of its clean
    # blue-sky pixels; this leaves a smooth, clean gradient with no ghost outlines.
    out = a.copy()
    for y in range(170):
        clean = [x for x in range(W) if (not ed[y, x]) and a[y, x, 2] > a[y, x, 0] + 20 and a[y, x, 2] > a[y, x, 1] + 5]
        if not clean or not ed[y].any():
            continue
        med = np.median(a[y, clean, :], axis=0).astype(np.int16)
        out[y, ed[y]] = med
    clean_base = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    clean_base.save(os.path.join(PREV, 'background_hd_cloudless.png'))

    # --- separate the right attic shutter so it can swing on a hinge
    sx0, sy0, sx1, sy1 = 616, 180, 627, 217
    shutter = clean_base.crop((sx0, sy0, sx1, sy1)).convert('RGBA')
    shutter.save(os.path.join(ART, 'amb_shutter.png'))
    save_preview(shutter, 'amb_shutter.png', 7)
    arr = np.array(clean_base)
    for y in range(sy0, sy1):
        for i in range(sx1 - sx0):
            arr[y, sx0 + i] = arr[y, 628 + i]   # clone the neighbouring blue wall boards
    patched = Image.fromarray(arr)

    # --- transparent leaf layers for gentle canopy sway + wind gusts
    for name, box in [('left', (0, 0, 270, 180)), ('right', (690, 0, 960, 175)),
                      ('mid', (330, 100, 520, 230))]:
        x0, y0, x1, y1 = box
        crop = np.array(patched.crop(box)).astype(int)
        rr, gg, bb = crop[:, :, 0], crop[:, :, 1], crop[:, :, 2]
        m = (gg > bb * 1.08) & (gg > rr * 0.80) & (gg > 25)
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        rgba[:, :, :3] = crop[:, :, :3].astype(np.uint8)
        rgba[:, :, 3] = (m * 255).astype(np.uint8)
        sway = Image.fromarray(rgba, 'RGBA')
        sway.save(os.path.join(ART, 'amb_sway_%s.png' % name))
        save_preview(sway, 'amb_sway_%s.png' % name, 2)

    # --- 21:9 side continuation uses only outer forest strips, never houses
    wide = Image.new('RGB', (1440, 540))
    ls = patched.crop((0, 0, 120, 540)); rs = patched.crop((840, 0, 960, 540))
    wide.paste(ls, (0, 0)); wide.paste(ls.transpose(Image.FLIP_LEFT_RIGHT), (120, 0))
    wide.paste(patched, (240, 0))
    wide.paste(rs.transpose(Image.FLIP_LEFT_RIGHT), (1200, 0)); wide.paste(rs, (1320, 0))
    wide.save(os.path.join(ART, 'background_hd.png'))
    patched.save(os.path.join(PREV, 'background_hd_center.png'))
    wide.save(os.path.join(PREV, 'background_hd_wide.png'))
    print('saved background_hd.png', wide.size)
    return wide, patched


# ------------------------------------------------------------------ UI: sunset + star
def build_ui_fx():
    stops = [(0.0, 92, 78, 168, .30), (0.15, 182, 94, 162, .40), (0.33, 244, 110, 144, .48),
             (0.48, 255, 137, 119, .55), (0.57, 255, 174, 105, .60), (0.62, 255, 190, 125, .26),
             (0.72, 255, 190, 140, 0.0), (1.0, 255, 190, 140, 0.0)]
    H = 512; W = 16
    grad = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = grad.load()
    for y in range(H):
        t = y / (H - 1)
        for i in range(len(stops) - 1):
            y0, r0, g0, b0, a0 = stops[i]; y1, r1, g1, b1, a1 = stops[i + 1]
            if y0 <= t <= y1:
                f = (t - y0) / (y1 - y0)
                c = (round(r0 + (r1 - r0) * f), round(g0 + (g1 - g0) * f), round(b0 + (b1 - b0) * f), round((a0 + (a1 - a0) * f) * 255))
                for x in range(W): px[x, y] = c
                break
    grad.save(os.path.join(UI, 'ui_sunset_grad.png'))
    grad.resize((32, 512), Image.Resampling.NEAREST).save(os.path.join(PREV, 'ui_sunset_grad_preview.png'))
    # one hand-drawn star (19x19 virtual pixels)
    N = 19; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); px = im.load()
    c = (N - 1) / 2
    for y in range(N):
        for x in range(N):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            ax, ay = abs(dx), abs(dy)
            val = 0.0
            if min(ax, ay) <= 0.55 and max(ax, ay) <= 8.6:
                val = max(val, 1.0 - max(ax, ay) / 8.8)
            d1, d2 = abs(dx - dy) / 1.414, abs(dx + dy) / 1.414
            if min(d1, d2) <= 0.55 and r <= 4.2:
                val = max(val, 0.75 * (1.0 - r / 4.4))
            val = max(val, 1.0 if r <= 1.8 else 0.0)
            if r <= 3.3 and r > 1.8: val = max(val, 0.23 * (3.3 - r))
            if val > 0.06:
                col = (255, 244, 193, int(min(1.0, val) * 255))
                px[x, y] = col
    im.save(os.path.join(UI, 'ui_star.png'))
    dark = Image.new('RGBA', (N * 8, N * 8), (22, 17, 44, 255)); dark.alpha_composite(im.resize((N * 8, N * 8), Image.Resampling.NEAREST))
    dark.convert('RGB').save(os.path.join(PREV, 'ui_star_preview.png'))
    print('saved ui_sunset_grad.png ui_star.png')


# ------------------------------------------------------------------ actors
def draw_bird(pose):
    W, H = 24, 14
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    dark = (28, 42, 48, 255); mid = (60, 78, 82, 255); light = (128, 145, 137, 255)
    if pose == 0:          # wings up
        left = [(11.3, 6.4), (9.2, 4.1), (5.4, 1.0), (2.3, 0.8), (4.7, 3.2), (7.2, 5.2), (9.7, 6.7)]
        right = [(12.7, 6.4), (14.8, 4.1), (18.6, 1.0), (21.7, 0.8), (19.3, 3.2), (16.8, 5.2), (14.3, 6.7)]
    elif pose == 1:        # glide, wings half spread
        left = [(11.2, 6.2), (8.2, 4.6), (4.7, 3.3), (1.2, 3.8), (4.4, 5.3), (8.0, 6.2), (10.8, 7.1)]
        right = [(12.8, 6.2), (15.8, 4.6), (19.3, 3.3), (22.8, 3.8), (19.6, 5.3), (16.0, 6.2), (13.2, 7.1)]
    else:                  # wings down
        left = [(11.4, 6.4), (9.1, 8.3), (5.8, 10.6), (2.2, 12.9), (4.9, 9.5), (7.3, 7.5), (9.8, 6.2)]
        right = [(12.6, 6.4), (14.9, 8.3), (18.2, 10.6), (21.8, 12.9), (19.1, 9.5), (16.7, 7.5), (14.2, 6.2)]
    ga.poly(d, [(10.6, 6.8), (5.2, 4.8), (7.4, 7.1), (5.3, 9.1), (10.9, 7.9)], dark)
    ga.poly(d, left, dark); ga.poly(d, right, dark)
    ga.poly(d, [(9.0, 5.7), (5.2, 2.0), (6.2, 4.2), (9.2, 6.3)], mid)
    ga.poly(d, [(15.0, 5.7), (18.8, 2.0), (17.8, 4.2), (14.8, 6.3)], mid)
    # warm belly, dark head, tiny beak; keeps the silhouette readable against sky
    ga.ell(d, (10.3, 6.2, 17.0, 8.8), (123, 116, 88, 255))
    ga.ell(d, (15.0, 4.5, 18.7, 7.9), dark)
    ga.poly(d, [(18.0, 6.0), (21.3, 6.6), (18.2, 7.2)], (191, 146, 77, 255))
    ga.ell(d, (17.0, 5.7, 17.8, 6.4), light)
    ga.line(d, [(8.2, 6.0), (6.4, 5.0)], mid, .6)
    return img


def build_birds():
    for i in range(3):
        crisp_finish(draw_bird(i), 24, 14, 'amb_bird_%d.png' % i, colors=20, alpha_cut=110)


def draw_bunny(pose):
    W, H = 24, 16
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    fur = (151, 113, 77, 255); dark = (83, 57, 38, 255); light = (213, 178, 128, 255)
    cream = (239, 225, 192, 255); pink = (208, 148, 132, 255); eye = (31, 22, 16, 255)
    if pose == 0:  # gathered, ready to jump
        ga.ell(d, (1.6, 6.3, 6.6, 11.0), cream)                       # tail
        ga.ell(d, (4.6, 5.8, 16.7, 12.5), fur, dark, .55)              # body
        ga.ell(d, (8.3, 8.6, 17.0, 12.4), light)
        ga.ell(d, (5.0, 7.8, 11.0, 12.8), fur, dark, .5)               # haunch
        ga.ell(d, (4.4, 10.8, 10.2, 13.5), light)
        ga.ell(d, (14.4, 11.2, 18.4, 13.0), light)                     # front paw
        ga.ell(d, (12.6, 4.6, 19.8, 10.8), fur, dark, .55)             # head
        # two long ears swept back
        ga.poly(d, [(15.8, 4.9), (12.6, 1.6), (10.3, 1.0), (11.2, 3.2), (15.0, 6.3)], fur, dark)
        ga.poly(d, [(18.0, 4.8), (15.5, 1.4), (13.2, 0.9), (14.0, 3.0), (16.6, 5.8)], fur, dark)
        ga.ell(d, (12.5, 2.2, 14.3, 4.6), pink)
        ga.ell(d, (14.8, 2.0, 16.6, 4.2), pink)
        ga.ell(d, (17.1, 6.5, 18.4, 8.0), eye)
        ga.ell(d, (17.2, 6.6, 17.8, 7.2), cream)
        ga.ell(d, (19.0, 7.8, 20.4, 8.7), pink)
        ga.line(d, [(19.5, 8.4), (21.0, 8.0)], dark, .55)
    else:          # stretched leap
        ga.ell(d, (1.3, 5.9, 6.0, 10.4), cream)
        ga.ell(d, (3.6, 5.3, 19.8, 11.8), fur, dark, .55)
        ga.ell(d, (8.2, 7.9, 19.0, 11.6), light)
        ga.ell(d, (1.4, 8.2, 7.2, 11.8), fur, dark, .5)                # hind leg stretched back
        ga.ell(d, (0.6, 10.2, 5.4, 12.8), light)
        ga.ell(d, (18.8, 9.8, 23.0, 12.2), fur, dark, .5)              # front legs forward
        ga.ell(d, (16.5, 4.0, 23.0, 10.1), fur, dark, .55)             # head
        ga.poly(d, [(18.7, 4.5), (16.8, 1.5), (14.2, 0.7), (15.1, 3.0), (18.0, 6.1)], fur, dark)
        ga.poly(d, [(20.6, 4.3), (19.3, 1.3), (16.8, 0.8), (17.6, 2.7), (19.4, 5.4)], fur, dark)
        ga.ell(d, (16.0, 2.0, 17.8, 4.1), pink)
        ga.ell(d, (18.3, 1.8, 20.0, 3.8), pink)
        ga.ell(d, (20.4, 6.1, 21.7, 7.6), eye)
        ga.ell(d, (20.5, 6.2, 21.1, 6.8), cream)
        ga.ell(d, (22.0, 7.2, 23.4, 8.1), pink)
        ga.line(d, [(22.6, 7.9), (23.4, 7.2)], dark, .5)
    return img


def build_bunnies():
    for i in range(2):
        crisp_finish(draw_bunny(i), 24, 16, 'amb_bunny_%d.png' % i, colors=26, alpha_cut=100)


def draw_tractor(pose):
    W, H = 38, 22
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    red = (170, 62, 43, 255); red_l = (213, 96, 66, 255); red_d = (105, 36, 31, 255)
    tire = (34, 33, 31, 255); rim = (158, 142, 103, 255); hub = (91, 79, 58, 255)
    glass = (151, 196, 210, 255); glass_l = (219, 234, 226, 255); steel = (77, 86, 89, 255)
    # chassis / engine hood
    ga.poly(d, [(5.5, 12.2), (34.2, 11.2), (35.6, 14.3), (34.6, 17.2), (8.0, 17.4), (5.5, 15.5)], red_d)
    ga.poly(d, [(16.6, 8.8), (33.8, 8.7), (36.1, 10.4), (35.5, 14.3), (34.0, 16.2), (16.4, 16.2)], red, red_d)
    ga.poly(d, [(17.0, 9.3), (33.1, 9.2), (35.1, 10.6), (34.6, 12.1), (17.0, 12.4)], red_l)
    ga.rect(d, (32.2, 12.0, 35.4, 16.3), red_d, radius=.7)
    for k in range(3):
        ga.line(d, [(32.5 + k * 1.0, 12.5), (32.4 + k * 1.0, 15.8)], steel, .5)
    # cab, roots, window
    ga.poly(d, [(8.4, 5.0), (17.5, 4.4), (19.0, 8.4), (19.5, 13.1), (8.0, 13.2)], red)
    ga.poly(d, [(8.2, 4.7), (17.3, 4.0), (17.4, 8.1), (8.3, 8.3)], red_l)
    ga.poly(d, [(10.0, 5.7), (15.0, 5.4), (15.6, 10.6), (10.3, 10.9)], glass, steel)
    ga.poly(d, [(10.4, 6.0), (11.5, 5.9), (11.6, 10.2), (10.6, 10.5)], glass_l)
    ga.line(d, [(12.9, 5.5), (13.0, 10.8)], steel, .55)
    ga.poly(d, [(7.2, 3.8), (18.4, 3.2), (18.7, 4.7), (7.2, 5.2)], (78, 55, 40, 255))
    ga.line(d, [(8.7, 9.8), (8.6, 13.1)], red_d, .6)
    ga.line(d, [(16.7, 8.8), (16.8, 13.0)], red_d, .55)
    # exhaust stack
    ga.rect(d, (17.8, 2.1, 19.5, 9.0), steel, radius=.4)
    ga.rect(d, (17.3, 1.5, 20.0, 2.6), (106, 102, 79, 255), radius=.4)
    # wheels: rear big, front small; spokes flip between the two frames
    for (cx, cy, r) in [(10.0, 16.0, 5.5), (29.2, 17.0, 4.1)]:
        ga.ell(d, (cx - r, cy - r, cx + r, cy + r), tire, (22, 22, 20, 255))
        ga.ell(d, (cx - r * .62, cy - r * .62, cx + r * .62, cy + r * .62), rim, hub, .5)
        ga.ell(d, (cx - r * .23, cy - r * .23, cx + r * .23, cy + r * .23), hub)
        for k in range(4):
            a = (k * math.pi / 2) + (pose * math.pi / 4) + 0.3
            ga.line(d, [(cx + math.cos(a) * r * .25, cy + math.sin(a) * r * .25),
                        (cx + math.cos(a) * r * .58, cy + math.sin(a) * r * .58)], hub, .75)
    # tiny headlamp and exhaust cap highlight
    ga.ell(d, (32.2, 11.2, 34.0, 12.8), (245, 212, 120, 255), None)
    ga.line(d, [(10.3, 4.0), (16.4, 3.6)], (234, 139, 96, 255), .55)
    return img


def build_tractor():
    for i in range(2):
        crisp_finish(draw_tractor(i), 38, 22, 'amb_tractor_%d.png' % i, colors=32, alpha_cut=100)


def draw_butterfly(col_main, col_hi, pose):
    W, H = 14, 11
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    dark = (63, 48, 38, 255); body = (47, 37, 29, 255)
    # body
    ga.line(d, [(7.0, 4.1), (7.0, 7.8)], body, .9)
    ga.ell(d, (6.5, 2.7, 7.5, 4.2), dark)
    ga.line(d, [(6.7, 3.0), (5.4, 1.3)], dark, .4)
    ga.line(d, [(7.3, 3.0), (8.6, 1.3)], dark, .4)
    if pose == 0:
        ga.poly(d, [(6.4, 4.5), (3.7, 1.5), (1.4, 0.9), (0.8, 3.4), (2.0, 5.4), (6.3, 5.6)], col_main, dark)
        ga.poly(d, [(7.6, 4.5), (10.3, 1.5), (12.6, 0.9), (13.2, 3.4), (12.0, 5.4), (7.7, 5.6)], col_main, dark)
        ga.poly(d, [(6.3, 5.6), (2.1, 6.4), (1.2, 8.3), (3.6, 9.7), (6.2, 7.5)], col_hi, dark)
        ga.poly(d, [(7.7, 5.6), (11.9, 6.4), (12.8, 8.3), (10.4, 9.7), (7.8, 7.5)], col_hi, dark)
        ga.ell(d, (2.4, 2.5, 3.5, 3.8), (250, 243, 204, 255))
        ga.ell(d, (10.5, 2.5, 11.6, 3.8), (250, 243, 204, 255))
        ga.ell(d, (8.0, 3.5, 8.9, 4.4), dark)
    else:
        ga.poly(d, [(6.4, 4.2), (5.1, 1.5), (6.0, 3.0), (6.4, 6.8), (5.7, 8.9), (6.7, 7.0)], col_main, dark)
        ga.poly(d, [(7.6, 4.2), (8.9, 1.5), (8.0, 3.0), (7.6, 6.8), (8.3, 8.9), (7.3, 7.0)], col_main, dark)
        ga.ell(d, (4.9, 3.7, 6.4, 6.6), col_main, dark)
        ga.ell(d, (7.6, 3.7, 9.1, 6.6), col_main, dark)
        ga.line(d, [(5.8, 4.7), (5.8, 5.8)], col_hi, .6)
        ga.line(d, [(8.2, 4.7), (8.2, 5.8)], col_hi, .6)
    return img


def build_butterflies():
    for tag, main, hi in [('y', (235, 199, 77, 255), (248, 224, 131, 255)),
                          ('b', (113, 172, 211, 255), (173, 210, 230, 255))]:
        for i in range(2):
            crisp_finish(draw_butterfly(main, hi, i), 14, 11, 'amb_butterfly_%s_%d.png' % (tag, i),
                         colors=22, alpha_cut=90)


def draw_leaf(kind):
    W, H = 10, 7
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    cols = {'gold': ((139, 115, 33, 255), (224, 181, 55, 255), (250, 222, 103, 255)),
            'green': ((47, 76, 32, 255), (105, 139, 51, 255), (161, 179, 77, 255)),
            'red': ((124, 58, 31, 255), (204, 92, 52, 255), (234, 151, 87, 255))}[kind]
    ga.poly(d, [(0.7, 4.0), (2.0, 1.4), (5.5, 0.6), (9.1, 2.2), (8.2, 4.8), (4.4, 6.6)], cols[0], None)
    ga.poly(d, [(1.5, 4.1), (2.5, 1.9), (5.3, 1.4), (8.0, 2.5), (7.2, 4.4), (4.2, 5.8)], cols[1], None)
    ga.poly(d, [(2.3, 3.6), (3.2, 2.4), (5.0, 2.1), (6.8, 2.8), (5.1, 3.7)], cols[2], None)
    ga.line(d, [(1.0, 4.1), (4.3, 4.0), (8.6, 2.6)], cols[0], .55)
    ga.line(d, [(4.2, 4.0), (6.1, 5.8)], cols[0], .45)
    return img


def build_leaves():
    for kind in ('gold', 'green', 'red'):
        crisp_finish(draw_leaf(kind), 10, 7, 'amb_leaf_%s.png' % kind, colors=18, alpha_cut=90)


def draw_smoke(seed):
    W, H = 32, 32
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    rnd = random.Random(713 + seed)
    # a few lumpy puffs: shade first, then lighter body and sunlit top
    lumps = [(16 + rnd.uniform(-1, 1), 18 + rnd.uniform(-1, 1), 10 + rnd.uniform(-1, 1)),
             (11 + rnd.uniform(-1.5, 1.5), 17 + rnd.uniform(-1.5, 1.5), 6.5 + rnd.uniform(-.8, .8)),
             (21 + rnd.uniform(-1.5, 1.5), 16 + rnd.uniform(-1.5, 1.5), 6.5 + rnd.uniform(-.8, .8)),
             (15 + rnd.uniform(-1.5, 1.5), 11.5 + rnd.uniform(-1.5, 1.5), 6.2 + rnd.uniform(-.8, .8))]
    for cx, cy, r in lumps:
        ga.ell(d, (cx - r, cy - r + 1.2, cx + r, cy + r + 1.2), (151, 151, 145, 255))
    for cx, cy, r in lumps:
        ga.ell(d, (cx - r * .93, cy - r * .93, cx + r * .93, cy + r * .93), (200, 198, 177, 255))
    for cx, cy, r in lumps:
        ga.ell(d, (cx - r * .72, cy - r * .80, cx + r * .64, cy + r * .45), (230, 224, 196, 255))
    for cx, cy, r in lumps[:3]:
        ga.ell(d, (cx - r * .36, cy - r * .52, cx + r * .25, cy - r * .1), (247, 240, 214, 255))
    small = img.resize((W, H), Image.Resampling.LANCZOS)
    arr = np.array(small)
    arr[:, :, 3] = np.where(arr[:, :, 3] > 35, arr[:, :, 3], 0).astype(np.uint8)
    rgb = Image.fromarray(arr[:, :, :3]).quantize(colors=18, method=Image.Quantize.MEDIANCUT,
                                                   dither=Image.Dither.NONE).convert('RGB')
    out = rgb; out.putalpha(Image.fromarray(arr[:, :, 3]))
    out.save(os.path.join(ART, 'amb_smoke_%d.png' % seed))
    save_preview(out, 'amb_smoke_%d.png' % seed, 4)
    return out


def build_smoke():
    frames = [draw_smoke(i) for i in range(4)]
    print('saved amb_smoke_0..3.png')


def draw_babushka(pose):
    """34x54 HD px. pose: 0 walk A, 1 walk B, 2 wave A, 3 wave B."""
    W, H = 34, 54
    img = ga.canvas(W, H); d = ImageDraw.Draw(img)
    scarf = (188, 71, 56, 255); scarf_l = (229, 111, 82, 255); scarf_d = (123, 40, 35, 255)
    skin = (231, 185, 147, 255); skin_d = (188, 134, 104, 255); hair = (215, 210, 195, 255)
    coat = (47, 77, 83, 255); coat_l = (75, 110, 113, 255); coat_d = (27, 51, 57, 255)
    apron = (228, 214, 174, 255); apron_d = (172, 152, 110, 255)
    skirt = (81, 48, 69, 255); skirt_l = (112, 69, 93, 255); boot = (52, 37, 29, 255)
    basket = (151, 102, 55, 255); basket_d = (94, 59, 33, 255); basket_l = (199, 145, 76, 255)
    # boots (one forward in the second walk frame)
    if pose == 1:
        ga.ell(d, (7.5, 49.0, 15.5, 53.6), boot)
        ga.ell(d, (18.5, 48.2, 26.0, 53.5), boot)
        ga.line(d, [(10.0, 49.5), (10.0, 52.5)], (83, 61, 45, 255), .55)
    else:
        ga.ell(d, (9.5, 49.0, 17.0, 53.6), boot)
        ga.ell(d, (18.0, 49.0, 25.5, 53.6), boot)
        ga.line(d, [(20.0, 49.6), (20.0, 52.5)], (83, 61, 45, 255), .55)
    # long skirt with two folds
    ga.poly(d, [(10.0, 32.0), (25.5, 32.0), (28.0, 48.7), (7.4, 48.7)], skirt, coat_d)
    ga.poly(d, [(10.5, 33.0), (14.0, 33.0), (11.5, 47.7), (8.3, 47.7)], skirt_l)
    ga.line(d, [(19.0, 35.0), (18.2, 47.5)], (56, 33, 48, 255), .65)
    ga.line(d, [(23.3, 34.5), (25.0, 47.5)], (56, 33, 48, 255), .5)
    # winter coat / cardigan
    ga.poly(d, [(10.2, 19.6), (14.5, 18.2), (23.0, 18.3), (27.0, 21.0), (27.6, 31.0), (25.4, 35.4),
                (9.4, 35.4), (7.3, 31.0), (7.8, 23.2)], coat, coat_d)
    ga.poly(d, [(9.6, 22.0), (13.5, 20.0), (13.2, 24.0), (9.0, 27.5)], coat_l)
    # knitted apron with pocket and waist tie
    ga.poly(d, [(14.5, 25.8), (23.7, 25.8), (24.8, 43.0), (13.2, 43.0)], apron, apron_d)
    ga.poly(d, [(17.8, 30.0), (22.7, 30.0), (23.0, 37.8), (18.3, 38.0)], (217, 199, 154, 255), apron_d)
    ga.line(d, [(18.4, 31.0), (22.0, 31.0)], apron_d, .45)
    ga.line(d, [(17.0, 43.0), (17.0, 47.0)], (153, 133, 97, 255), .5)
    # tiny folk embroidery on the coat: red/gold stitches
    for (x, y) in [(10.2, 27.0), (11.3, 29.2), (23.4, 21.6), (24.8, 27.0), (11.4, 24.6), (9.0, 30.5)]:
        ga.poly(d, [(x - .8, y), (x, y - 1.0), (x + .8, y), (x, y + .9)], (212, 102, 78, 255))
        ga.ell(d, (x - .35, y - .25, x + .35, y + .35), (244, 208, 129, 255))
    # left arm holding a basket
    ga.line(d, [(9.1, 22.2), (6.4, 27.5), (6.0, 31.0)], coat_d, 3.3)
    ga.line(d, [(9.1, 22.2), (6.5, 27.5)], coat_l, .9)
    ga.ell(d, (4.5, 29.6, 8.6, 33.4), skin, skin_d, .45)
    # basket handle and woven body
    ga.line(d, [(6.2, 33.0), (4.2, 35.0), (3.6, 39.0)], basket_d, 1.0)
    ga.ell(d, (0.7, 36.0, 9.6, 44.0), basket, basket_d, .65)
    for y in (38.0, 39.8, 41.6):
        ga.line(d, [(1.7, y), (8.9, y + .4)], basket_d, .45)
    ga.line(d, [(4.0, 36.8), (3.4, 43.4)], basket_l, .8)
    ga.line(d, [(6.8, 37.0), (6.9, 43.2)], basket_l, .55)
    # neck + face, with grey fringe under the scarf
    ga.rect(d, (15.2, 16.5, 19.3, 21.3), skin_d, radius=1)
    ga.ell(d, (11.0, 8.0, 23.2, 19.6), skin, (137, 87, 66, 255), .55)
    ga.ell(d, (11.7, 8.7, 22.5, 14.4), hair)
    # rosy cheeks, eyes, kind smile
    ga.ell(d, (11.9, 13.4, 14.8, 15.8), (223, 144, 121, 255))
    ga.ell(d, (19.5, 13.4, 22.4, 15.8), (223, 144, 121, 255))
    ga.ell(d, (14.3, 12.4, 15.5, 14.0), (48, 35, 32, 255))
    ga.ell(d, (19.0, 12.4, 20.2, 14.0), (48, 35, 32, 255))
    ga.ell(d, (14.6, 12.45, 15.0, 12.9), (250, 236, 207, 255))
    ga.ell(d, (19.3, 12.45, 19.7, 12.9), (250, 236, 207, 255))
    ga.line(d, [(15.2, 16.0), (17.3, 17.2), (19.6, 15.9)], (137, 76, 66, 255), .65)
    ga.line(d, [(17.0, 14.0), (16.7, 15.3), (18.1, 15.3)], (180, 121, 96, 255), .55)
    ga.line(d, [(12.4, 10.0), (15.3, 9.2)], hair, .9)
    ga.line(d, [(19.0, 9.1), (21.2, 9.8)], hair, .9)
    # red scarf over head, with border and folk dots
    ga.ell(d, (8.0, 3.2, 25.0, 18.5), scarf, scarf_d, .65)
    ga.ell(d, (10.8, 6.4, 22.6, 18.8), skin, None)
    ga.poly(d, [(12.0, 8.0), (16.5, 5.6), (22.4, 9.0), (21.2, 5.8), (16.7, 3.9), (12.0, 6.0)], scarf, scarf_d)
    ga.line(d, [(10.2, 7.0), (10.0, 15.0), (12.3, 18.1)], scarf_l, .65)
    ga.line(d, [(15.2, 4.7), (20.4, 5.4)], scarf_l, .55)
    ga.ell(d, (11.7, 11.0, 12.8, 12.0), (247, 203, 135, 255))
    ga.ell(d, (21.0, 13.2, 22.0, 14.1), (247, 203, 135, 255))
    ga.ell(d, (10.0, 14.3, 11.0, 15.3), (247, 203, 135, 255))
    ga.ell(d, (23.3, 10.4, 24.2, 11.3), (247, 203, 135, 255))
    # draw the features after the scarf, otherwise the face fill hides them
    ga.ell(d, (11.8, 8.4, 22.4, 13.0), hair)
    ga.ell(d, (11.9, 13.3, 14.8, 15.7), (223, 144, 121, 255))
    ga.ell(d, (19.5, 13.3, 22.4, 15.7), (223, 144, 121, 255))
    ga.ell(d, (14.25, 12.4, 15.55, 14.1), (48, 35, 32, 255))
    ga.ell(d, (18.95, 12.4, 20.25, 14.1), (48, 35, 32, 255))
    ga.ell(d, (14.55, 12.5, 14.95, 12.9), (250, 236, 207, 255))
    ga.ell(d, (19.25, 12.5, 19.65, 12.9), (250, 236, 207, 255))
    ga.line(d, [(13.3, 11.3), (15.1, 11.0)], (159, 148, 127, 255), .55)
    ga.line(d, [(19.3, 11.0), (21.0, 11.3)], (159, 148, 127, 255), .55)
    ga.line(d, [(15.2, 16.0), (17.3, 17.2), (19.7, 15.9)], (137, 76, 66, 255), .7)
    ga.line(d, [(17.0, 14.0), (16.7, 15.3), (18.2, 15.3)], (180, 121, 96, 255), .55)
    ga.ell(d, (13.3, 17.8, 16.2, 20.3), scarf_d)          # knot under the chin
    ga.ell(d, (14.2, 18.6, 15.0, 19.5), scarf_l)
    # right arm: wave frames raise a hand; walking frames just swing it
    if pose >= 2:
        dx = 0.9 if pose == 3 else 0.0
        ga.line(d, [(24.6, 22.2), (27.1, 17.2), (27.0 + dx, 12.0)], coat_d, 3.1)
        ga.line(d, [(24.8, 22.3), (27.3, 17.2)], coat_l, 1.0)
        ga.ell(d, (24.8 + dx, 7.6, 29.2 + dx, 12.6), skin, skin_d, .55)
        ga.ell(d, (25.1 + dx, 7.2, 26.5 + dx, 9.5), skin, None)
        ga.line(d, [(26.1 + dx, 8.2), (26.3 + dx, 11.2)], skin_d, .45)
        ga.line(d, [(27.2 + dx, 8.0), (27.3 + dx, 11.4)], skin_d, .45)
        ga.line(d, [(28.3 + dx, 8.2), (28.4 + dx, 11.1)], skin_d, .45)
        ga.ell(d, (24.7 + dx, 10.6, 28.9 + dx, 13.2), coat_d)
    else:
        ga.line(d, [(24.8, 22.2), (27.1, 27.4), (26.2, 32.0)], coat_d, 3.1)
        ga.line(d, [(24.9, 22.4), (26.9, 27.4)], coat_l, .9)
        ga.ell(d, (24.7, 30.4, 28.5, 33.8), skin, skin_d, .45)
    return img


def build_babushka():
    for i in range(4):
        crisp_finish(draw_babushka(i), 34, 54, 'amb_babushka_%d.png' % i, colors=40, alpha_cut=100)


if __name__ == '__main__':
    build_landscape()
    build_ui_fx()
    build_birds()
    build_bunnies()
    build_tractor()
    build_butterflies()
    build_leaves()
    build_smoke()
    build_babushka()
    print('WOODLAND ambient art complete')
