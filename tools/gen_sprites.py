import os, random
from PIL import Image, ImageDraw

random.seed(1234)

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.abspath(os.path.join(HERE, '..', 'Assets', 'Resources', 'Art'))
PREVIEW = os.path.abspath(os.path.join(HERE, '..', 'previews'))
os.makedirs(ART, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)


def lerp3(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def save(img, name):
    img.save(os.path.join(ART, name))
    p = img.resize((img.width * 8, img.height * 8), Image.NEAREST)
    p.save(os.path.join(PREVIEW, name))
    print('saved', name, img.size)


def draw_background():
    W, H = 480, 270
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    px = img.load()
    horizon = 158
    sky_top = (64, 150, 220)
    sky_hor = (186, 220, 245)
    grass_top = (96, 178, 70)
    grass_bot = (52, 120, 48)
    for y in range(H):
        if y < horizon:
            c = lerp3(sky_top, sky_hor, y / horizon)
        else:
            c = lerp3(grass_top, grass_bot, (y - horizon) / (H - horizon))
        for x in range(W):
            px[x, y] = c + (255,)
    d = ImageDraw.Draw(img)
    # sun
    sx, sy, sr = 400, 42, 20
    d.ellipse([sx - sr - 7, sy - sr - 7, sx + sr + 7, sy + sr + 7], fill=(255, 232, 150, 90))
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 214, 90, 255))
    # clouds
    def cloud(cx, cy, s):
        d.ellipse([cx - s * 2, cy - s, cx, cy + s], fill=(255, 255, 255, 230))
        d.ellipse([cx - s, cy - int(s * 1.5), cx + s, cy + int(s * 0.5)], fill=(255, 255, 255, 230))
        d.ellipse([cx + int(s * 0.5), cy - s, cx + int(s * 2.5), cy + s], fill=(255, 255, 255, 230))
    cloud(90, 58, 8)
    cloud(220, 34, 10)
    cloud(300, 90, 7)
    # distant forest silhouette
    for i in range(48):
        h = random.randint(14, 34)
        x0 = i * 10
        d.polygon([(x0 - 2, horizon), (x0 + 4, horizon - h), (x0 + 10, horizon)], fill=(62, 118, 58, 255))
    # mid-ground trees
    def tree(cx, base, h, col):
        d.polygon([(cx, base - h), (cx - 14, base), (cx + 14, base)], fill=col)
        d.rectangle([cx - 3, base - 4, cx + 3, base + 4], fill=(90, 64, 40, 255))
    tree(40, horizon + 20, 70, (50, 130, 60, 255))
    tree(455, horizon + 18, 60, (46, 122, 56, 255))
    tree(26, horizon + 30, 46, (60, 140, 66, 255))
    # grass texture
    for _ in range(900):
        x = random.randint(0, W - 1)
        y = random.randint(horizon, H - 1)
        tone = random.choice([(70, 150, 60, 255), (110, 190, 80, 255), (40, 100, 40, 255)])
        d.line([(x, y), (x, y - random.randint(2, 5))], fill=tone)
    # dirt patch (center)
    cx = W // 2
    d.ellipse([cx - 72, H - 80, cx + 72, H - 4], fill=(130, 96, 60, 255))
    d.ellipse([cx - 60, H - 66, cx + 60, H - 8], fill=(146, 108, 68, 255))
    for _ in range(40):
        x = random.randint(cx - 72, cx + 72)
        y = random.randint(H - 82, H - 40)
        d.line([(x, y), (x + 2, y - 4)], fill=(90, 140, 70, 255))
    # fence (left)
    for fx in range(10, 120, 22):
        d.rectangle([fx, horizon + 6, fx + 6, horizon + 34], fill=(120, 88, 52, 255))
    d.rectangle([8, horizon + 12, 130, horizon + 18], fill=(130, 96, 58, 255))
    d.rectangle([8, horizon + 26, 130, horizon + 32], fill=(130, 96, 58, 255))
    # house (right)
    hx, hy = 352, horizon + 2
    d.rectangle([hx, hy, hx + 56, hy + 40], fill=(150, 116, 70, 255))
    d.polygon([(hx - 6, hy), (hx + 28, hy - 24), (hx + 62, hy)], fill=(120, 70, 40, 255))
    d.rectangle([hx + 10, hy + 12, hx + 24, hy + 30], fill=(110, 180, 220, 255))
    d.rectangle([hx + 36, hy + 18, hx + 50, hy + 40], fill=(96, 66, 40, 255))
    return img


def draw_stump():
    S = 64
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # top wood surface
    d.ellipse([12, 8, 52, 26], fill=(180, 140, 90, 255), outline=(120, 85, 50, 255))
    d.ellipse([18, 13, 46, 22], outline=(150, 112, 68, 255))
    d.ellipse([24, 16, 40, 20], outline=(150, 112, 68, 255))
    # body
    d.polygon([(12, 17), (52, 17), (56, 64), (8, 64)], fill=(110, 78, 46, 255))
    for i in range(5):
        x = 16 + i * 8
        d.line([(x, 22), (x + 2, 62)], fill=(86, 58, 32, 255))
    # root flares
    d.polygon([(8, 56), (2, 64), (16, 64)], fill=(96, 68, 40, 255))
    d.polygon([(56, 56), (62, 64), (48, 64)], fill=(96, 68, 40, 255))
    # crack on top
    d.line([(30, 9), (34, 20)], fill=(90, 60, 35, 255), width=2)
    return img


def draw_log(crack=0):
    W, H = 64, 32
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8, 6, 56, 26], radius=10, fill=(140, 100, 62, 255))
    for x in range(12, 54, 6):
        d.line([(x, 7), (x, 25)], fill=(104, 74, 44, 255))
    d.ellipse([4, 8, 16, 24], fill=(185, 150, 100, 255), outline=(120, 88, 54, 255))
    d.ellipse([7, 11, 13, 21], outline=(150, 115, 70, 255))
    if crack >= 1:
        d.line([(22, 6), (34, 8)], fill=(70, 48, 28, 255), width=2)
        d.line([(30, 7), (38, 12)], fill=(70, 48, 28, 255))
    if crack >= 2:
        d.line([(20, 7), (40, 6)], fill=(60, 40, 22, 255), width=2)
        d.line([(24, 8), (30, 14)], fill=(60, 40, 22, 255))
    return img


def draw_half(left=True):
    W, H = 32, 24
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if left:
        d.rectangle([2, 4, 20, 22], fill=(140, 100, 62, 255))
        d.ellipse([12, 4, 30, 22], fill=(150, 108, 66, 255), outline=(120, 88, 54, 255))
        d.ellipse([14, 8, 22, 20], fill=(185, 150, 100, 255))
    else:
        d.rectangle([12, 4, 30, 22], fill=(140, 100, 62, 255))
        d.ellipse([2, 4, 20, 22], fill=(150, 108, 66, 255), outline=(120, 88, 54, 255))
        d.ellipse([10, 8, 18, 20], fill=(185, 150, 100, 255))
    return img


def draw_axe():
    W, H = 48, 64
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([21, 18, 27, 64], fill=(156, 120, 74, 255))
    d.line([(23, 18), (23, 64)], fill=(120, 90, 52, 255))
    d.polygon([(14, 8), (44, 8), (44, 16), (30, 20), (14, 16)], fill=(168, 172, 182, 255))
    d.polygon([(44, 8), (48, 10), (48, 14), (44, 16)], fill=(210, 214, 224, 255))
    d.line([(16, 10), (42, 10)], fill=(200, 204, 214, 255))
    d.rectangle([20, 14, 28, 22], fill=(110, 114, 126, 255))
    return img


def draw_log_stand(crack=0):
    W, H = 32, 48
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # top face (rings)
    d.ellipse([4, 2, 28, 18], fill=(185, 150, 100, 255), outline=(120, 88, 54, 255))
    d.ellipse([8, 6, 24, 14], outline=(150, 115, 70, 255))
    d.ellipse([12, 9, 20, 12], outline=(150, 115, 70, 255))
    # bark body
    d.rectangle([4, 10, 28, 46], fill=(140, 100, 62, 255))
    for x in range(6, 28, 5):
        d.line([(x, 12), (x, 44)], fill=(104, 74, 44, 255))
    # crack
    if crack >= 1:
        d.line([(16, 3), (18, 14)], fill=(70, 48, 28, 255), width=2)
    if crack >= 2:
        d.line([(12, 5), (20, 6)], fill=(60, 40, 22, 255), width=2)
        d.line([(15, 6), (22, 13)], fill=(60, 40, 22, 255))
    return img


def draw_coin():
    S = 16
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, 14, 14], fill=(235, 190, 60, 255), outline=(170, 125, 30, 255))
    d.ellipse([4, 4, 12, 12], outline=(255, 225, 120, 255))
    d.line([(8, 5), (8, 11)], fill=(200, 150, 40, 255))
    return img


def draw_chip():
    S = 8
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(1, 7), (4, 1), (7, 7)], fill=(150, 108, 66, 255))
    d.line([(4, 1), (4, 7)], fill=(110, 78, 46, 255))
    return img


save(draw_background(), 'background.png')
save(draw_stump(), 'stump.png')
save(draw_log(0), 'log_whole.png')
save(draw_log(1), 'log_crack1.png')
save(draw_log(2), 'log_crack2.png')
save(draw_log_stand(0), 'log_stand.png')
save(draw_log_stand(1), 'log_stand_crack1.png')
save(draw_log_stand(2), 'log_stand_crack2.png')
save(draw_half(True), 'log_half_left.png')
save(draw_half(False), 'log_half_right.png')
save(draw_axe(), 'axe.png')
save(draw_coin(), 'coin.png')
save(draw_chip(), 'wood_chip.png')
print('DONE sprites')
