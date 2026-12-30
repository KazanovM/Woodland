"""Prepare the hand-supplied detailed sprites for the 64 px / world pixel grid.

The supplied PNGs are nearest-neighbour upscales of much smaller canvases:
  stump / axe / firewood pile: 5 px blocks
  log:                        12 px blocks
Keeping those blocks as texture pixels would make the sprites gigantic in the
game.  This script restores their native pixel grids and derives the gameplay
states of the log (upright, two cracked stages, two split halves) from the
single log image.  The four unmodified inputs live next to this tool's output
in art_direction/in_game_v2/source/.
"""

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "art_direction" / "in_game_v2" / "source"
ART = ROOT / "Assets" / "Resources" / "Art"

# Colours sampled from the supplied log.  The cracks use its own outline tone.
CRACK = (80, 38, 48, 255)


def load_native(name, block):
    """Undo a nearest-neighbour upscale and verify that no detail is invented."""
    image = Image.open(SOURCE / name).convert("RGBA")
    width, height = image.size
    if width % block or height % block:
        raise ValueError(f"{name}: {width}x{height} is not divisible by {block}")
    native = image.resize((width // block, height // block), Image.Resampling.NEAREST)
    # Every source block must be uniform, otherwise resampling could drop detail.
    for y in range(native.height):
        for x in range(native.width):
            expected = native.getpixel((x, y))
            for dy in range(block):
                for dx in range(block):
                    if image.getpixel((x * block + dx, y * block + dy)) != expected:
                        raise ValueError(f"{name}: non-uniform {block}px block at {x},{y}")
    alpha = native.getchannel("A")
    if {value for _, value in alpha.getcolors(maxcolors=256)} - {0, 255}:
        raise ValueError(f"{name}: expected a hard pixel-art alpha mask")
    return native


def polyline(image, points):
    """Rasterise a connected one-pixel pixel-art line, clipped to the cut face."""
    pixels = image.load()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if 0 <= x0 < image.width and 0 <= y0 < image.height and pixels[x0, y0][3]:
                pixels[x0, y0] = CRACK
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# The axe lands just above the centre of the crown.  The main fracture runs into
# the dark seam that already exists in the supplied log; side cracks radiate out.
MAIN_CRACK = [(60, 20), (59, 24), (60, 28), (59, 32), (58, 35), (58, 38)]
CRACK_1 = [
    MAIN_CRACK,
    [(59, 27), (55, 28), (52, 30), (49, 32), (48, 35)],
    [(60, 27), (64, 27), (67, 29), (71, 29), (74, 31)],
]
CRACK_2 = CRACK_1 + [
    [(59, 27), (55, 24), (51, 23), (46, 24), (43, 26), (39, 29), (36, 30)],
    [(60, 28), (65, 25), (70, 24), (75, 25), (79, 28), (82, 31), (84, 33)],
    [(59, 32), (56, 33), (54, 35), (52, 38), (49, 40)],
    [(59, 34), (63, 34), (67, 36), (70, 39), (72, 43), (72, 46)],
    [(60, 28), (62, 31), (62, 35), (65, 38), (65, 41)],
]


def split_boundary(y):
    """The fracture line used to cut the final two pieces out of the same log."""
    traced = {
        20: 60, 21: 60, 22: 59, 23: 59, 24: 59, 25: 59, 26: 60, 27: 60,
        28: 60, 29: 60, 30: 59, 31: 59, 32: 59, 33: 59, 34: 58, 35: 58,
        36: 58, 37: 58, 38: 58,
    }
    if y < 20:
        return 60
    if y in traced:
        return traced[y]
    if y <= 68:
        return 59
    if y <= 88:
        return 57
    if y <= 98:
        return 58
    return 57


def make_halves(upright):
    left = upright.copy()
    right = upright.copy()
    la, ra = left.load(), right.load()
    for y in range(upright.height):
        cut = split_boundary(y)
        for x in range(upright.width):
            if upright.getpixel((x, y))[3] == 0:
                continue
            # The cut column belongs to both pieces: it is the dark seam which
            # outlines the fresh split when the two halves fly apart.
            if x > cut:
                la[x, y] = (0, 0, 0, 0)
            elif x < cut:
                ra[x, y] = (0, 0, 0, 0)
    return left, right


def make_chip():
    """A 16 px wood splinter using only colours from the supplied log."""
    rows = [
        "................",
        "................",
        ".........DD.....",
        "........DssD....",
        ".......DssDDD...",
        "......DssDLLLD..",
        ".....DssDLOOLD..",
        "....DssDLOOOOD..",
        "...DssDLOOOD....",
        "..DssDLOOOD.....",
        "..DsDLOOOD......",
        "..DDLOOOD.......",
        "...DLOOD........",
        "....DDD.........",
        "................",
        "................",
    ]
    palette = {
        "D": (80, 38, 48, 255),
        "s": (181, 90, 72, 255),
        "L": (255, 209, 134, 255),
        "O": (240, 151, 81, 255),
    }
    if len(rows) != 16 or any(len(row) != 16 for row in rows):
        raise ValueError("chip must stay on a 16x16 grid")
    chip = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                chip.putpixel((x, y), palette[key])
    return chip


def save(image, name):
    image.save(ART / name, optimize=True)
    print(f"{name}: {image.width}x{image.height}")


def main():
    stump = load_native("stump_detailed.png", 5)
    axe = load_native("axe_detailed.png", 5)
    pile = load_native("firewood_pile_detailed.png", 5)
    log = load_native("log_detailed.png", 12)

    # The log artwork faces left.  A quarter turn clockwise stands it up, crown
    # to the sky, for the stump.  All variants keep the original 120x120 pivot.
    upright = log.transpose(Image.Transpose.ROTATE_270)

    save(stump, "stump.png")
    save(axe, "axe.png")
    save(pile, "firewood_pile.png")
    save(log, "log_whole.png")
    save(upright, "log_stand.png")

    crack1 = upright.copy()
    for path in CRACK_1:
        polyline(crack1, path)
    save(crack1, "log_stand_crack1.png")

    crack2 = upright.copy()
    for path in CRACK_2:
        polyline(crack2, path)
    save(crack2, "log_stand_crack2.png")

    half_left, half_right = make_halves(upright)
    save(half_left, "log_half_left.png")
    save(half_right, "log_half_right.png")
    save(make_chip(), "wood_chip.png")


if __name__ == "__main__":
    main()
