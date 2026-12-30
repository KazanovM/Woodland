"""WOODLAND ambience animatic v1.
Builds a clean animated backdrop from the approved 1280x540 style frame:
separates clouds/smoke/shutter, adds pixel-exact wind, birds, tractor, hare,
babushka, butterflies and falling leaves. Produces an MP4/GIF preview and
sprite/FX layers. Does NOT touch gameplay props or the game HUD.
"""
import os, sys, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
# helpers (cv2 / imageio) live in _pydeps
sys.path.insert(0, os.path.join(HERE, '_pydeps'))
import cv2
import imageio
import gen_art_v2 as ga
import style_frame_v1 as sf
import gen_ambient as ga2

OUT = os.path.join(ROOT, 'art_direction', 'anim_v1')
os.makedirs(OUT, exist_ok=True)
for sub in ('sprites', 'frames'):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
BG_SRC = os.path.join(ROOT, 'art_direction', 'v1', '00_background.png')
FONT = sf.FONT


def load_rgb(p):
    return np.array(Image.open(p).convert('RGB'))


# ------------------------------------------------------------------ layer separation
def build_layers():
    bg = load_rgb(BG_SRC)
    H, W, _ = bg.shape
    a = bg.astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = a.max(2); mn = a.min(2)
    white = (mx > 135) & ((mx - mn) < 68)
    white[300:] = False
    seen = np.zeros((H, W), bool)
    comps = []
    for y in range(300):
        for x in range(W):
            if not (white[y, x] and not seen[y, x]):
                continue
            st = [(y, x)]; seen[y, x] = True; coords = []
            while st:
                yy, xx = st.pop(); coords.append((yy, xx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < 300 and 0 <= nx < W and white[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; st.append((ny, nx))
            if len(coords) > 500:
                xs = [q for p, q in coords]; ys = [p for p, q in coords]
                comps.append({'coords': coords, 'box': (min(xs), min(ys), max(xs) + 1, max(ys) + 1),
                              'area': len(coords)})

    smoke = None; clouds = []
    for c in comps:
        x0, y0, x1, y1 = c['box']
        if c['area'] > 3000 and y0 > 80 and y1 > 200 and x1 < 420:
            smoke = c
        elif y0 < 160 and x0 > 200:
            clouds.append(c)
    print('clouds', [c['box'] for c in clouds], 'smoke', smoke['box'] if smoke else None)

    # ---------------- clouds: RGBA sprites, then remove the baked clouds
    cloud_mask_all = np.zeros((H, W), np.uint8)
    cloud_sprites = []
    for i, c in enumerate(clouds):
        m = np.zeros((H, W), bool)
        for yy, xx in c['coords']: m[yy, xx] = True
        # 2px halo captured in the sprite, so the original pose is pixel-perfect
        dm = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8), iterations=1).astype(bool)
        x0, y0, x1, y1 = c['box']
        dm = dm & ~((np.indices((H, W))[0] > 235) & ~m)   # never drag roof/dark area far below the cloud
        ys, xs = np.where(dm)
        xx0, xx1, yy0, yy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        rgba = np.zeros((yy1 - yy0, xx1 - xx0, 4), np.uint8)
        rgba[:, :, :3] = bg[yy0:yy1, xx0:xx1]
        rgba[:, :, 3] = (dm[yy0:yy1, xx0:xx1] * 255).astype(np.uint8)
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'sprites', 'cloud_%d.png' % i))
        cloud_sprites.append({'index': i, 'x': int(xx0), 'y': int(yy0), 'w': int(xx1 - xx0), 'h': int(yy1 - yy0),
                              'center': [float((xx0 + xx1) / 2), float((yy0 + yy1) / 2)]})
        cloud_mask_all |= (dm * 255).astype(np.uint8)
    # Telea inpaint over the cloud mask for a clean sky plate
    clean = cv2.inpaint(bg, cloud_mask_all, 4, cv2.INPAINT_TELEA)

    # ---------------- smoke source mask and removal
    if smoke:
        sm = np.zeros((H, W), bool)
        for yy, xx in smoke['coords']: sm[yy, xx] = True
        # Captures the warm cream puff shadows as well: within the plume bbox add
        # warm light pixels that are spatially adjacent to the bright component.
        x0, y0, x1, y1 = smoke['box']
        sub = bg[y0:y1, x0:x1].astype(np.int16)
        rr, gg, bb = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        warm = (rr > 100) & (gg > 95) & (bb > 70) & ((rr - bb) < 85)
        base_m = sm[y0:y1, x0:x1]
        # grow from existing smoke mask into pale/warm neighbours, three passes
        gm = base_m.copy()
        for _ in range(4):
            grow = cv2.dilate(gm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & warm
            gm |= grow
        sm2 = np.zeros((H, W), bool); sm2[y0:y1, x0:x1] = gm
        # do not eat the chimney cap: smoke coords stop at y=219, keep from 214 down untouched
        sm2[214:] = False
        smoke_mask = sm2.astype(np.uint8) * 255
        clean = cv2.inpaint(clean, smoke_mask, 5, cv2.INPAINT_TELEA)
        # save the original painted plume as RGBA for a reference / animation source
        ys, xs = np.where(sm2)
        sy0, sy1, sx0, sx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.zeros((sy1 - sy0, sx1 - sx0, 4), np.uint8)
        rgba[:, :, :3] = bg[sy0:sy1, sx0:sx1]
        rgba[:, :, 3] = (sm2[sy0:sy1, sx0:sx1] * 255).astype(np.uint8)
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'sprites', 'smoke_source_original.png'))
        with open(os.path.join(OUT, 'smoke_original.json'), 'w') as f:
            json.dump({'x': int(sx0), 'y': int(sy0), 'w': int(sx1 - sx0), 'h': int(sy1 - sy0)}, f)
    else:
        smoke_mask = np.zeros((H, W), np.uint8)

    # ---------------- shutter: cut the right attic shutter and patch the blue wall
    shutter_box = (855, 133, 872, 191)  # x0,y0,x1,y1
    sx0, sy0, sx1, sy1 = shutter_box
    shutter = clean[sy0:sy1, sx0:sx1].copy()
    # copy the neighbouring wall boards instead of blurring a rectangular hole
    patched = clean.copy()
    src_x0 = sx1 + 3
    for y in range(sy0, sy1):
        patched[y, sx0:sx1] = clean[y, src_x0:src_x0 + (sx1 - sx0)]
    clean = patched
    Image.fromarray(shutter, 'RGB').convert('RGBA').save(os.path.join(OUT, 'sprites', 'shutter_closed.png'))

    Image.fromarray(clean).save(os.path.join(OUT, 'clean_plate_preview.png'))

    # ---------------- sky mask (flood from top through blue sky pixels)
    cb = clean.astype(np.int16)
    sky_like = (cb[:, :, 2] > cb[:, :, 0] + 25) & (cb[:, :, 2] > cb[:, :, 1] + 8) & (cb[:, :, 2] > 115)
    sky_like[330:] = False
    flood = np.zeros((H, W), bool)
    st = []
    for x in range(W):
        if sky_like[0, x]: flood[0, x] = True; st.append((0, x))
    while st:
        yy, xx = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = yy + dy, xx + dx
            if 0 <= ny < H and 0 <= nx < W and sky_like[ny, nx] and not flood[ny, nx]:
                flood[ny, nx] = True; st.append((ny, nx))
    # include original cloud holes, because those pixels now are clean sky too
    sky_mask = (flood | (cloud_mask_all > 0) | (smoke_mask > 0)).astype(np.uint8) * 255
    # closing fills tiny pinholes from antialiasing
    sky_mask = cv2.morphologyEx(sky_mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    Image.fromarray(sky_mask).save(os.path.join(OUT, 'sky_mask.png'))
    Image.fromarray(cloud_mask_all).save(os.path.join(OUT, 'cloud_mask.png'))
    Image.fromarray(smoke_mask).save(os.path.join(OUT, 'smoke_mask.png'))

    with open(os.path.join(OUT, 'layers.json'), 'w') as f:
        json.dump({'size': [W, H], 'clouds': cloud_sprites,
                   'shutter': {'x': sx0, 'y': sy0, 'w': sx1 - sx0, 'h': sy1 - sy0,
                               'hinge': [sx1, (sy0 + sy1) / 2]}}, f, indent=2)
    print('layers built', len(cloud_sprites), 'clouds')
    return clean, cloud_sprites, shutter


def build_layers2():
    """Layered sky trick: a movable painted sky (blue + clouds) over a sky plate,
    with the original foreground untouched. Avoids cloud inpainting altogether.
    The shutter only is patched out; smoke stays in the plate and is animated by
    a local fluid warp (no cutout, no duplicate edges).
    """
    bg = load_rgb(BG_SRC)
    H, W, _ = bg.shape
    a = bg.astype(np.int16)
    mx = a.max(2); mn = a.min(2)
    white = (mx > 135) & ((mx - mn) < 68); white[300:] = False
    seen = np.zeros((H, W), bool); comps = []
    for y in range(300):
        for x in range(W):
            if not (white[y, x] and not seen[y, x]): continue
            st = [(y, x)]; seen[y, x] = True; coords = []
            while st:
                yy, xx = st.pop(); coords.append((yy, xx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < 300 and 0 <= nx < W and white[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; st.append((ny, nx))
            if len(coords) > 500:
                xs = [q for p, q in coords]; ys = [p for p, q in coords]
                comps.append({'coords': coords, 'box': (min(xs), min(ys), max(xs) + 1, max(ys) + 1),
                              'area': len(coords)})
    smoke = None; clouds = []
    for c in comps:
        x0, y0, x1, y1 = c['box']
        if c['area'] > 3000 and y0 > 80 and y1 > 200 and x1 < 420: smoke = c
        elif y0 < 160 and x0 > 200: clouds.append(c)

    # --- patch only the right shutter out of the plate
    shutter_box = (855, 133, 872, 191)
    sx0, sy0, sx1, sy1 = shutter_box
    shutter_rgba = Image.fromarray(bg[sy0:sy1, sx0:sx1]).convert('RGBA')
    base = bg.copy()
    # copy blue boards from the right; this went cleanly behind the removed shutter
    for y in range(sy0, sy1):
        base[y, sx0:sx1] = bg[y, sx1 + 3:sx1 + 3 + (sx1 - sx0)]

    # --- sky mask on original painting: blue sky flood + selected white cloud components
    bb = base.astype(np.int16)
    blue = (bb[:, :, 2] > bb[:, :, 0] + 25) & (bb[:, :, 2] > bb[:, :, 1] + 8) & (bb[:, :, 2] > 115)
    blue[330:] = False
    flood = np.zeros((H, W), bool)
    st = []
    for x in range(W):
        if blue[0, x]: flood[0, x] = True; st.append((0, x))
    while st:
        yy, xx = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = yy + dy, xx + dx
            if 0 <= ny < H and 0 <= nx < W and blue[ny, nx] and not flood[ny, nx]:
                flood[ny, nx] = True; st.append((ny, nx))
    cloud_union = np.zeros((H, W), bool)
    for c in clouds:
        m = np.zeros((H, W), bool)
        for yy, xx in c['coords']: m[yy, xx] = True
        # generous halo so no pale edge is left behind on the foreground layer
        m = cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8), iterations=1).astype(bool)
        # keep the halo out of dark roofs/branches that are clearly not cloud
        # (allow light pixels only where the original was bright)
        cloud_union |= m
    # Second flood, now through blue + clouds: pockets of sky cut off by a cloud
    # become part of the movable sky too (otherwise they linger as frozen islands).
    sky_candidate = blue | cloud_union
    sky_mask = np.zeros((H, W), bool)
    st = []
    for x in range(W):
        if sky_candidate[0, x]: sky_mask[0, x] = True; st.append((0, x))
    while st:
        yy, xx = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = yy + dy, xx + dx
            if 0 <= ny < H and 0 <= nx < W and sky_candidate[ny, nx] and not sky_mask[ny, nx]:
                sky_mask[ny, nx] = True; st.append((ny, nx))
    sky_mask &= ~((np.indices((H, W))[0] > 300))

    # --- sky plate: per-row median of clean blue pixels
    plate = np.zeros((H, W, 3), np.uint8)
    meds = []
    for y in range(H):
        sel = (blue[y] & ~cloud_union[y])
        if sel.any():
            med = np.median(base[y, sel], axis=0)
        else:
            med = meds[-1] if meds else np.array([96, 180, 228])
        meds.append(med)
    meds = np.array(meds)
    # a gentle 5-row smoothing reduces banding in rows revealed during motion
    for ch in range(3):
        meds[:, ch] = np.convolve(meds[:, ch], np.ones(5) / 5, mode='same')
    plate[:] = meds[:, None, :].astype(np.uint8)
    Image.fromarray(plate).save(os.path.join(OUT, 'sky_plate.png'))

    # --- movable sky layer RGBA and static foreground RGBA
    sky_rgba = np.zeros((H, W, 4), np.uint8); sky_rgba[:, :, :3] = base
    sky_rgba[:, :, 3] = (sky_mask * 255).astype(np.uint8)
    Image.fromarray(sky_rgba, 'RGBA').save(os.path.join(OUT, 'sky_layer.png'))
    fg = np.zeros((H, W, 4), np.uint8); fg[:, :, :3] = base
    fg[:, :, 3] = ((~sky_mask) * 255).astype(np.uint8)
    Image.fromarray(fg, 'RGBA').save(os.path.join(OUT, 'foreground_layer.png'))
    Image.fromarray((sky_mask * 255).astype(np.uint8)).save(os.path.join(OUT, 'sky_mask2.png'))
    Image.fromarray(base).save(os.path.join(OUT, 'base_noshutter.png'))
    shutter_rgba.save(os.path.join(OUT, 'sprites', 'shutter_src.png'))

    # --- recomposition check at rest
    comp = Image.fromarray(plate).convert('RGBA'); comp.alpha_composite(Image.fromarray(sky_rgba, 'RGBA'))
    comp.alpha_composite(Image.fromarray(fg, 'RGBA'))
    comp.convert('RGB').save(os.path.join(OUT, 'recomposed_t0.png'))
    diff = np.abs(np.array(comp.convert('RGB')).astype(int) - bg.astype(int)).max(2)
    print('recompose changed pixels:', int((diff > 8).sum()), 'max', int(diff.max()), 'mean', float(diff.mean()))
    Image.fromarray((np.clip(diff * 6, 0, 255)).astype(np.uint8)).save(os.path.join(OUT, '_recompose_diff.png'))

    # --- smoke coverage mask for local fluid warp (no removal from the plate)
    if smoke:
        x0, y0, x1, y1 = smoke['box']
        x0 = max(0, x0 - 8); y0 = max(0, y0 - 6); x1 = min(W, x1 + 8); y1 = min(H, y1 + 8)
        sub = base[y0:y1, x0:x1].astype(np.int16)
        rr, gg, bb2 = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        warm = (rr > 102) & (gg > 98) & (bb2 > 62) & (rr >= gg * 0.92) & (gg < rr * 1.24) & ((rr - bb2) > 5)
        mm = np.zeros((H, W), np.uint8); mm[y0:y1, x0:x1] = warm.astype(np.uint8) * 255
        # take only the connected smoke blob touching the chimney column
        n, lab, stats, cents = cv2.connectedComponentsWithStats(mm, 8)
        keep = np.zeros_like(mm)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            if area > 120 and x < 410 and y < 300: keep[lab == i] = 255
        keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        Image.fromarray(keep).save(os.path.join(OUT, 'smoke_region_mask.png'))
        with open(os.path.join(OUT, 'smoke_original.json'), 'w') as f:
            json.dump({'box': [int(x0), int(y0), int(x1), int(y1)],
                       'chimney_x': 296, 'chimney_y': 211}, f)
        print('smoke region pixels', int((keep > 0).sum()))

    # --- cloud component metadata (they all live in the movable sky layer)
    cloud_meta = []
    for i, c in enumerate(clouds):
        x0, y0, x1, y1 = c['box']
        cloud_meta.append({'index': i, 'box': [x0, y0, x1, y1]})
    with open(os.path.join(OUT, 'layers2.json'), 'w') as f:
        json.dump({'size': [W, H], 'clouds': cloud_meta,
                   'shutter': {'box': shutter_box, 'hinge': [sx1, (sy0 + sy1) / 2]}}, f, indent=2)
    print('layers2 built')
    return base, sky_rgba, fg, plate


def build_layers3():
    """Final ambience plate: move only three self-contained cumulus clouds.
    Their full silhouettes (including blue-grey underpainting) are cut as RGBA
    and the old positions are rebuilt from each row's clean sky colour. The
    huge cloud bank cut by the top edge stays as a static backdrop. Smoke and
    all foliage stay baked in the plate and will be moved by local wind warps.
    """
    bg = load_rgb(BG_SRC)
    H, W, _ = bg.shape
    a = bg.astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    # cloud body + blue-grey under-shadow; excludes foliage and deep blue sky
    cand = (r > 62) & (b > 120) & ((r > 200) | (b > g - 20))
    boxes = [(345, 40, 497, 104), (415, 149, 479, 179), (680, 126, 752, 153)]
    cloud_layers = []
    all_mask = np.zeros((H, W), bool)
    for i, box in enumerate(boxes):
        x0, y0, x1, y1 = box
        x0 = max(0, x0 - 8); y0 = max(0, y0 - 8); x1 = min(W, x1 + 8); y1 = min(H, y1 + 8)
        m = np.zeros((H, W), np.uint8)
        m[y0:y1, x0:x1] = cand[y0:y1, x0:x1].astype(np.uint8) * 255
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
        keep = np.zeros_like(m)
        for k in range(1, n):
            if stats[k, cv2.CC_STAT_AREA] > 500:
                keep[lab == k] = 255
        # close antialias pinholes and include a one-pixel soft rim
        keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        keep = cv2.dilate(keep, np.ones((3, 3), np.uint8), iterations=1)
        ys, xs = np.where(keep > 0)
        sx0, sx1, sy0, sy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        rgba = np.zeros((sy1 - sy0, sx1 - sx0, 4), np.uint8)
        rgba[:, :, :3] = bg[sy0:sy1, sx0:sx1]
        rgba[:, :, 3] = keep[sy0:sy1, sx0:sx1]
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'sprites', 'cloud_%d.png' % i))
        cloud_layers.append({'index': i, 'x': int(sx0), 'y': int(sy0), 'w': int(sx1 - sx0), 'h': int(sy1 - sy0)})
        all_mask |= keep > 0
    # Fill only the removed cumulus silhouettes with local blue-sky colour.
    clean = cv2.inpaint(bg, all_mask.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA)
    Image.fromarray(clean).save(os.path.join(OUT, 'plate_v3.png'))

    # shutter patch only (same as previous step)
    sx0, sy0, sx1, sy1 = (855, 133, 872, 191)
    for y in range(sy0, sy1):
        clean[y, sx0:sx1] = clean[y, sx1 + 3:sx1 + 3 + (sx1 - sx0)]
    Image.fromarray(clean).save(os.path.join(OUT, 'plate_v3.png'))
    Image.fromarray(bg[sy0:sy1, sx0:sx1]).convert('RGBA').save(os.path.join(OUT, 'sprites', 'shutter_src.png'))

    # smoke region mask (only for local wind warp, not removed)
    x0, y0, x1, y1 = 232, 106, 392, 220
    warm = (r > 102) & (g > 98) & (b > 62) & (r >= g * 0.92) & (g < r * 1.24) & ((r - b) > 5)
    mm = np.zeros((H, W), np.uint8); mm[y0:y1, x0:x1] = warm[y0:y1, x0:x1].astype(np.uint8) * 255
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mm, 8)
    keep = np.zeros_like(mm)
    for k in range(1, n):
        sx, sy, sw, sh, area = stats[k]
        if area > 120 and sx < 410 and sy < 300: keep[lab == k] = 255
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    Image.fromarray(keep).save(os.path.join(OUT, 'smoke_region_mask.png'))
    with open(os.path.join(OUT, 'layers3.json'), 'w') as f:
        json.dump({'size': [W, H], 'clouds': cloud_layers,
                   'shutter': {'box': [sx0, sy0, sx1, sy1], 'hinge': [sx1, (sy0 + sy1) / 2]},
                   'smoke': {'box': [x0, y0, x1, y1], 'chimney_x': 296, 'chimney_y': 211}}, f, indent=2)
    print('layers3 built, cloud sprites:', cloud_layers)
    return clean


def _finish_sprite(canvas, out_w, out_h, name, colors=64):
    small = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    arr = np.array(small)
    # crisp pixel-art rim; keep only a little antialias softness
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 96, arr[:, :, 3], 0).astype(np.uint8)
    rgbim = Image.fromarray(arr[:, :, :3]).quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                                     dither=Image.Dither.NONE).convert('RGB')
    out = rgbim; out.putalpha(Image.fromarray(arr[:, :, 3]))
    out.save(os.path.join(OUT, 'sprites', name))
    return out


def build_actor_sprites():
    """Re-render the already approved little actors at 1.5-2x the original
    pixel budget, so they sit in the 1280x540 hi-bit plate. Same designs, no
    runtime upscaling, sprite sheets are final-size."""
    old_ss = ga.SS
    ga.SS = 8
    made = {}
    try:
        for i in range(3):
            c = ga2.draw_bird(i)
            made['bird_%d' % i] = _finish_sprite(c, 36, 21, 'bird_%d.png' % i, 32)
        for i in range(2):
            made['bunny_%d' % i] = _finish_sprite(ga2.draw_bunny(i), 56, 37, 'bunny_%d.png' % i, 44)
        for i in range(2):
            made['tractor_%d' % i] = _finish_sprite(ga2.draw_tractor(i), 57, 33, 'tractor_%d.png' % i, 48)
        for tag, main, hi in [('y', (235, 199, 77, 255), (248, 224, 131, 255)),
                              ('b', (113, 172, 211, 255), (173, 210, 230, 255))]:
            for i in range(2):
                made['butterfly_%s_%d' % (tag, i)] = _finish_sprite(
                    ga2.draw_butterfly(main, hi, i), 21, 17, 'butterfly_%s_%d.png' % (tag, i), 34)
        for kind in ('gold', 'green', 'red'):
            made['leaf_' + kind] = _finish_sprite(ga2.draw_leaf(kind), 12, 8, 'leaf_%s.png' % kind, 24)
        for i in range(4):
            made['babushka_%d' % i] = _finish_sprite(ga2.draw_babushka(i), 76, 121,
                                                     'babushka_%d.png' % i, 72)
    finally:
        ga.SS = old_ss
    # contact sheet for a quick art review
    sheet = Image.new('RGBA', (980, 420), (38, 52, 36, 255)); dr = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 8)
    x = 10; y = 24
    for name, im in made.items():
        big = im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
        if x + big.width > 970: x = 10; y += 180
        sheet.alpha_composite(big, (x, y))
        dr.text((x, y - 14), name, font=f, fill=(239, 224, 184, 255))
        x += big.width + 16
    sheet.convert('RGB').save(os.path.join(OUT, 'actor_sheet_preview.png'))
    print('actor sprites rebuilt:', len(made))
    return made


DURATION = 30.0
FPS = 12
N_FRAMES = int(DURATION * FPS)


def smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Scene:
    """In-memory animatic scene. All animation is deterministic in t (seconds)."""

    def __init__(self):
        self.bg = load_rgb(BG_SRC)
        self.H, self.W = self.bg.shape[:2]
        self.meta = json.load(open(os.path.join(OUT, 'layers3.json')))
        # --- animation base = original plate with ONLY the right shutter removed
        self.base = self.bg.copy()
        sx0, sy0, sx1, sy1 = self.meta['shutter']['box']
        for y in range(sy0, sy1):
            self.base[y, sx0:sx1] = self.bg[y, sx1 + 3:sx1 + 3 + (sx1 - sx0)]
        Image.fromarray(self.base).save(os.path.join(OUT, 'base_for_animation.png'))

        self.yy, self.xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        a = self.base.astype(np.float32)
        r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]

        # wind mask: green/yellow-green foliage and blades of grass
        green = ((g > r * 0.955) & (g > b * 1.10) & (g > 28)).astype(np.float32)
        # keep only structures that are rich in green; remove stray single pixels
        green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        green = cv2.GaussianBlur(green, (0, 0), 2.2)
        green = np.clip(green * 1.08, 0, 1)
        # far-ground grass moves less; tree crowns and the top fence-edge grass the most
        height_bias = np.clip(1.0 - np.maximum(0, self.yy - 390) / 500.0, 0.45, 1.0)
        self.wind_w = (green * height_bias).astype(np.float32)
        Image.fromarray((np.clip(self.wind_w, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'wind_weight.png'))

        # cloud drift weights taken from the clean cumulus silhouettes
        self.cloud_w = []
        for c in self.meta['clouds']:
            spr = np.array(Image.open(os.path.join(OUT, 'sprites', 'cloud_%d.png' % c['index'])))
            a_full = np.zeros((self.H, self.W), np.float32)
            hh, ww = spr.shape[:2]
            a_full[c['y']:c['y'] + hh, c['x']:c['x'] + ww] = spr[:, :, 3].astype(np.float32) / 255
            wgt = cv2.GaussianBlur(a_full, (0, 0), 9.0)
            wgt = np.clip(wgt, 0, 1)
            self.cloud_w.append(wgt)
        # three slightly different cloud tempos, all slow (loop at 30 s)
        self.cloud_amp = [12.0, -7.0, 6.0]
        self.cloud_phase = [0.0, 0.8, 1.9]

        # smoke: local warp weight, fading to zero at the chimney mouth
        sm = np.array(Image.open(os.path.join(OUT, 'smoke_region_mask.png'))).astype(np.float32) / 255
        sw = cv2.GaussianBlur(sm, (0, 0), 5.0)
        sw = np.clip(sw / max(float(sw.max()), 1e-6), 0, 1)
        age = np.clip((self.meta['smoke']['chimney_y'] - self.yy) / 95.0, 0, 1)
        self.smoke_w = (sw * age).astype(np.float32)

        # static meadow overlay (drawn in the approved style frame) and its wind
        self.fg_static = sf.build_meadow_decor()
        self.fg_static.save(os.path.join(OUT, 'foreground_meadow.png'))
        self.fg_w = np.clip((536.0 - self.yy) / 68.0, 0, 1).astype(np.float32)

        # sprites
        self.spr = {}
        for name in ['bird_0', 'bird_1', 'bird_2', 'bunny_0', 'bunny_1', 'tractor_0', 'tractor_1',
                     'butterfly_y_0', 'butterfly_y_1', 'butterfly_b_0', 'butterfly_b_1',
                     'leaf_gold', 'leaf_green', 'leaf_red', 'babushka_0', 'babushka_1',
                     'babushka_2', 'babushka_3']:
            self.spr[name] = Image.open(os.path.join(OUT, 'sprites', name + '.png')).convert('RGBA')

        # shutter frames: width projection shrinks around the right hinge as it opens
        self.shutter_src = Image.open(os.path.join(OUT, 'sprites', 'shutter_src.png')).convert('RGBA')
        self.shutter_h = self.shutter_src.height
        self.shutter_frames = []
        for k in range(17):
            amt = k / 16.0
            nw = int(round(self.shutter_src.width * (1.0 - 0.40 * amt)))
            fr = Image.new('RGBA', self.shutter_src.size, (0, 0, 0, 0))
            if nw == self.shutter_src.width:
                fr = self.shutter_src.copy()
            else:
                shr = self.shutter_src.resize((max(1, nw), self.shutter_h), Image.Resampling.LANCZOS)
                if amt > 0.15:  # the sliver turns a little away from the sun
                    arr = np.array(shr).astype(np.float32)
                    arr[:, :, :3] *= (1.0 - 0.09 * amt)
                    shr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
                fr.paste(shr, (self.shutter_src.width - nw, 0), shr)
            self.shutter_frames.append(fr)

        # falling leaves for the first gust
        r = random.Random(6217)
        self.leaves = []
        for i in range(28):
            birth = r.uniform(2.15, 5.45)
            kind = r.choice(['leaf_gold', 'leaf_gold', 'leaf_gold', 'leaf_green', 'leaf_red'])
            self.leaves.append({
                'birth': birth, 'x0': r.uniform(-20, 920), 'y0': r.uniform(15, 170),
                'vx': r.uniform(62, 128), 'vy': r.uniform(10, 24), 'phase': r.uniform(0, 6.283),
                'life': r.uniform(4.6, 7.6), 'kind': kind, 'flip': r.choice([False, True]),
                'sway': r.uniform(7, 16), 'rot': r.uniform(5.0, 8.5)})

        self.bubble = self._make_bubble('Здравствуйте, милок!')

    # ------------------------------------------------------------------ helpers
    def gust(self, t):
        return math.exp(-((t - 4.25) / 1.12) ** 2)

    def shutter_amount(self, t):
        if t < 4.0 or t > 14.0:
            return 0.0
        u = t - 4.0
        # springy one-off swing after the gust pushes it; dies down in a few seconds
        a = abs(math.sin(u * 2.9)) * math.exp(-u * 0.46) * 0.96
        return max(0.0, min(1.0, a))

    def speech_visible(self, t):
        return 21.05 <= t <= 23.55

    def _make_bubble(self, text):
        pf = os.path.join(HERE, 'fonts', 'PixelifySans.ttf')
        font = ImageFont.truetype(pf, 26)
        tmp = Image.new('RGBA', (10, 10)); dd = ImageDraw.Draw(tmp)
        bb = dd.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + 34, 48
        out = Image.new('RGBA', (w, h + 12), (0, 0, 0, 0))
        dr = ImageDraw.Draw(out)
        # pixel cut-corner parchment + dark outline and a drop shadow
        cut = 4
        pts = [(cut, 0), (w - cut - 1, 0), (w - 1, cut), (w - 1, h - cut - 1), (w - cut - 1, h - 1),
               (cut, h - 1), (0, h - cut - 1), (0, cut)]
        dr.polygon([(x + 3, y + 4) for x, y in pts], fill=(28, 22, 16, 120))
        dr.polygon(pts, fill=(37, 24, 16, 255))
        inner = [(4, 3), (w - 6, 3), (w - 4, 5), (w - 4, h - 6), (w - 6, h - 4), (4, h - 4), (3, h - 6), (3, 5)]
        dr.polygon(inner, fill=(245, 232, 197, 255))
        dr.line([(5, 4), (w - 7, 4)], fill=(255, 248, 219, 255), width=1)
        dr.line([(5, h - 6), (w - 7, h - 6)], fill=(192, 163, 112, 255), width=1)
        # tail pointing down-left toward the speaker
        dr.polygon([(34, h - 4), (48, h - 4), (31, h + 10)], fill=(37, 24, 16, 255))
        dr.polygon([(35, h - 5), (44, h - 5), (32, h + 6)], fill=(245, 232, 197, 255))
        dr.text((17, 8 - bb[1]), text, font=font, fill=(57, 37, 24, 255))
        return out

    def cloud_displacement(self, t):
        wsum = np.zeros((self.H, self.W), np.float32)
        for i, wgt in enumerate(self.cloud_w):
            amp, ph = self.cloud_amp[i], self.cloud_phase[i]
            off = amp * (0.5 - 0.5 * math.cos(2 * math.pi * t / 30.0 + ph))
            wsum += wgt * off
        return wsum

    def warp_base(self, t):
        g = self.gust(t)
        # canopy / grass breeze: slow wave plus a stronger shiver in the gust
        # all frequencies here divide 30 s so the in-game loop closes seamlessly
        phase = 2 * math.pi * t / 5.0 + self.xx * 0.040 + self.yy * 0.022
        dx_w = self.wind_w * ((0.88 + 2.55 * g) * np.sin(phase) +
                              0.72 * g * np.sin(t * 3.35 + self.xx * 0.075 + self.yy * 0.05))
        dy_w = self.wind_w * ((0.28 + 0.62 * g) * np.cos(phase + 1.1))
        # clouds: very slow opposing drifts, feathered into still sky
        dx_c = self.cloud_displacement(t)
        # chimney smoke: local fluid warp, anchored at the chimney mouth
        dx_s = self.smoke_w * (3.0 * np.sin(t * 1.0472 + self.yy * 0.052) +
                               0.95 * np.sin(t * 0.6283 + self.xx * 0.027))
        dy_s = self.smoke_w * (1.25 + 0.85 * np.sin(t * 0.6283) +
                               1.45 * np.sin(t * 1.0472 + self.xx * 0.046 + 1.2))
        mapx = (self.xx - dx_w - dx_c - dx_s).astype(np.float32)
        mapy = (self.yy - dy_w - dy_s).astype(np.float32)
        warped = cv2.remap(self.base, mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        return Image.fromarray(warped).convert('RGBA')

    def warp_foreground(self, t):
        g = self.gust(t)
        arr = np.array(self.fg_static)
        # roots anchored at the bottom; flower heads and grass tips move more
        phase = 2 * math.pi * t / 4.1 + self.xx * 0.058 + self.yy * 0.027
        dx = self.fg_w * ((1.0 + 2.3 * g) * np.sin(phase) +
                          0.8 * g * np.sin(t * 3.1 + self.xx * 0.08))
        mx = (self.xx - dx).astype(np.float32)
        out = cv2.remap(arr, mx, self.yy.astype(np.float32), cv2.INTER_NEAREST,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        return Image.fromarray(out, 'RGBA')

    @staticmethod
    def put(frame, spr, x, y, opacity=1.0):
        x = int(round(x)); y = int(round(y))
        if opacity <= 0.01:
            return
        if opacity < 0.999:
            spr = spr.copy()
            alpha = spr.getchannel('A').point(lambda v: int(v * opacity + .5))
            spr.putalpha(alpha)
        if x >= frame.width or y >= frame.height or x + spr.width <= 0 or y + spr.height <= 0:
            return
        frame.paste(spr, (x, y), spr)

    # ------------------------------------------------------------------ dynamic layers
    def draw_birds(self, frame, t):
        if t < 0.55 or t > 9.9:
            return
        age = t - 0.55
        leader = -95 + 153 * age
        offsets = [(0, 0, 0.0), (37, 13, 0.8), (55, -6, 1.5), (88, 9, 2.1)]
        for i, (ox, oy, ph) in enumerate(offsets):
            x = leader + ox + 9 * math.sin(t * .8 + ph)
            y = 71 + oy + 11 * math.sin(t * .72 + ph * 1.4) + 6 * math.sin(t * .31 + i)
            wing = int(t * 9.5 + ph * 1.7 + i * .4) % 3
            self.put(frame, self.spr['bird_%d' % wing], x, y, 0.94)

    def draw_tractor(self, frame, t):
        if t < 8.7 or t > 14.35:
            return
        u = (t - 8.7) / 5.65
        x = 486 + (527 - 486) * smooth01(u)
        y = 350 - (1 if math.sin(t * 10.6) > 0.25 else 0)
        alpha = smooth01(u / 0.16) * smooth01((1 - u) / 0.16)
        pose = int((t - 8.7) * 9.5) % 2
        self.put(frame, self.spr['tractor_%d' % pose], x, y, alpha)

    def draw_bunny(self, frame, t):
        if t < 9.35 or t > 15.05:
            return
        age = t - 9.35
        x = -64 + 267 * age
        if x > 1320: return
        hop = abs(math.sin(age * 12.3))
        y = 462 - 6.2 * hop
        pose = int(age * 9.0) % 2
        self.put(frame, self.spr['bunny_%d' % pose], x, y, 1.0)

    def babushka_state(self, t):
        """(centre_x, top_left_y, sprite_name, flip, speech_on) or None."""
        w = self.spr['babushka_0'].width; h = self.spr['babushka_0'].height
        start_t = 15.7
        start_c = 1325.0; stop_c = 1034.0; speed = 57.0
        arrive = start_t + (start_c - stop_c) / speed
        wave_end = arrive + 3.0
        leave_end = wave_end + (start_c - stop_c) / speed
        if t < start_t or t >= leave_end: return None
        top = 399
        if t < arrive:
            c = start_c - speed * (t - start_t)
            pose = int((t - start_t) * 5.6) % 2; flip = False; speech = False
        elif t < wave_end:
            c = stop_c; pose = 2 + int((t - arrive) * 2.9) % 2; flip = False
            speech = self.speech_visible(t)
        else:
            c = stop_c + speed * (t - wave_end)
            pose = int((t - wave_end) * 5.6) % 2; flip = True; speech = False
        return c, top, 'babushka_%d' % pose, flip, speech

    def draw_babushka(self, frame, t):
        st = self.babushka_state(t)
        if not st: return
        c, top, name, flip, speech = st
        spr = self.spr[name]
        if flip:
            spr = spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.put(frame, spr, c - spr.width / 2, top, 1.0)
        if speech:
            bx = int(c - self.bubble.width / 2 + 4)
            by = top - self.bubble.height + 3
            frame.paste(self.bubble, (bx, by), self.bubble)

    def draw_butterflies(self, frame, t):
        routes = [
            ('y', 652, 421, 62, 17, .67, 0.2, 23),
            ('b', 862, 444, 53, 15, .52, 1.3, 19),
            ('y', 779, 402, 38, 11, .43, 2.6, 18),
        ]
        for tag, cx, cy, rx, ry, sp, ph, size in routes:
            x = cx + rx * math.sin(t * sp + ph) + 11 * math.sin(t * sp * 2.1 + ph * 2)
            y = cy + ry * math.sin(t * sp * 1.63 + ph + .8) + 5 * math.sin(t * 1.17 + ph)
            pose = int(t * 7.6 + ph * 3) % 2
            spr = self.spr['butterfly_%s_%d' % (tag, pose)]
            if math.cos(t * sp + ph) < 0:
                spr = spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            self.put(frame, spr, x - spr.width / 2, y - spr.height / 2, .98)

    def draw_leaves(self, frame, t):
        g = self.gust(t)
        for p in self.leaves:
            age = t - p['birth']
            if age <= 0 or age >= p['life']:
                continue
            x = p['x0'] + p['vx'] * age + p['sway'] * math.sin(age * 2.4 + p['phase'])
            y = p['y0'] + p['vy'] * age + 10.5 * age * age + 7 * math.sin(age * 3.1 + p['phase'])
            op = min(1.0, age / 0.35) * min(1.0, (p['life'] - age) / 0.75)
            spr = self.spr[p['kind']]
            if p['flip'] ^ (int(age * p['rot']) % 2 == 0):
                spr = spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            self.put(frame, spr, x, y, max(0, min(1, op)))

    def frame(self, t):
        fr = self.warp_base(t)
        # shutter after warp (hinge on the right edge of its opening)
        sx0, sy0, sx1, sy1 = self.meta['shutter']['box']
        amt = self.shutter_amount(t)
        k = int(round(amt * 16))
        fr.paste(self.shutter_frames[k], (sx0, sy0), self.shutter_frames[k])
        self.draw_birds(fr, t)
        self.draw_tractor(fr, t)
        self.draw_bunny(fr, t)
        self.draw_babushka(fr, t)
        fg = self.warp_foreground(t)
        fr.alpha_composite(fg) if hasattr(fr, 'alpha_composite') else fr.paste(fg, (0, 0), fg)
        self.draw_butterflies(fr, t)
        self.draw_leaves(fr, t)
        return fr.convert('RGB')


    def game_backdrop_frame(self, t):
        """Only the parts requested for the in-game build:
        clouds, foliage/grass, smoke, shutter, birds and wind-blown leaves.
        No hare, tractor, babushka, foreground flower layer or butterflies.
        """
        fr = self.warp_base(t)
        sx0, sy0, sx1, sy1 = self.meta['shutter']['box']
        amt = self.shutter_amount(t)
        k = int(round(amt * 16))
        fr.paste(self.shutter_frames[k], (sx0, sy0), self.shutter_frames[k])
        self.draw_birds(fr, t)
        self.draw_leaves(fr, t)
        return fr.convert('RGB')


def render_stills(scene, times, prefix='_still'):
    for t in times:
        im = scene.frame(t)
        im.save(os.path.join(OUT, '%s_%05.2f.png' % (prefix, t)))
        print('still', t)


KEY_TIMES = [0.0, 1.7, 2.9, 4.4, 5.2, 7.8, 10.4, 12.2, 16.5, 19.4, 22.0, 24.2]


def render_animatic(make_gif=True):
    sc = Scene()
    mp4 = os.path.join(OUT, 'woodland_ambience_v1.mp4')
    keys_dir = os.path.join(OUT, 'keyframes')
    os.makedirs(keys_dir, exist_ok=True)
    key_idx = {int(round(t * FPS)): t for t in KEY_TIMES}
    writer = imageio.get_writer(mp4, fps=FPS, codec='libx264', quality=8, pixelformat='yuv420p',
                                macro_block_size=1, ffmpeg_log_level='error')
    low_frames = []
    gif_indices = {int(round(k * 1.5)) for k in range(int(DURATION * 8))}
    try:
        for i in range(N_FRAMES):
            t = i / FPS
            im = sc.frame(t)
            arr = np.array(im)
            writer.append_data(arr)
            if i in key_idx:
                im.save(os.path.join(keys_dir, 't_%05.2f.png' % key_idx[i]))
            if make_gif and i in gif_indices:
                low_frames.append(im.resize((480, 203), Image.Resampling.LANCZOS))
            if i % 60 == 0:
                print('frame', i, '/', N_FRAMES, 't=%.1f' % t, flush=True)
    finally:
        writer.close()
    # poster / contact sheet
    make_contact_sheet(keys_dir)
    if make_gif:
        gif = os.path.join(OUT, 'woodland_ambience_v1_preview.gif')
        pal_frames = []
        for im in low_frames:
            p = im.convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
            pal_frames.append(p)
        pal_frames[0].save(gif, save_all=True, append_images=pal_frames[1:], duration=125, loop=0,
                           optimize=True, disposal=2)
        print('gif saved', os.path.getsize(gif))
    print('animatic saved', mp4, os.path.getsize(mp4))


def make_contact_sheet(keys_dir):
    labels = {
        0.0: '0.0 с  ·  штиль: облака, листва, дым, бабочки',
        1.7: '1.7 с  ·  стая птиц идёт через небо',
        2.9: '2.9 с  ·  порыв ветра, первые листья',
        4.4: '4.4 с  ·  пик порыва: листья и створка окна',
        5.2: '5.2 с  ·  птицы и створка, листва сильнее гнётся',
        7.8: '7.8 с  ·  ветер стихает, листья опадают',
        10.4: '10.4 с  ·  трактор вдали и зайчик на лугу',
        12.2: '12.2 с  ·  зайчик пересекает поляну',
        16.5: '16.5 с  ·  бабушка входит справа',
        19.4: '19.4 с  ·  бабушка подходит к окну',
        22.0: '22.0 с  ·  машет рукой и здоровается',
        24.2: '24.2 с  ·  уходит обратно',
    }
    cw, ch = 640, 270
    cap = 32
    cols = 3
    rows = (len(KEY_TIMES) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * (ch + cap)), (24, 20, 17))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf', 17)
    except Exception:
        font = ImageFont.load_default()
    for k, t in enumerate(KEY_TIMES):
        col, row = k % cols, k // cols
        x = col * cw; y = row * (ch + cap)
        fr = Image.open(os.path.join(keys_dir, 't_%05.2f.png' % t)).convert('RGB').resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(fr, (x, y + cap))
        d.rectangle((x, y, x + cw, y + cap), fill=(36, 26, 19))
        d.text((x + 10, y + 5), labels.get(t, '%.1f с' % t), font=font, fill=(241, 224, 184))
    sheet.save(os.path.join(OUT, 'woodland_ambience_v1_contact_sheet.jpg'), quality=92)
    print('contact sheet saved')


if __name__ == '__main__':
    build_layers3()
    build_actor_sprites()
    render_animatic(make_gif=True)
