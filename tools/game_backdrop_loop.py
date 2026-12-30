"""Render the in-game 1280x540 ambience loop from the painting-only animatic.
Kept: clouds, foliage/grass sway, smoke, attic shutter, birds, falling leaves.
Removed: hare, tractor, babushka, foreground flower layer, butterflies.
"""
import os, sys, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import animatic_v1 as av
import imageio

ROOT = av.ROOT
STREAM = os.path.join(ROOT, 'Assets', 'StreamingAssets')
ARCHIVE = os.path.join(ROOT, 'art_direction', 'in_game_v1')
os.makedirs(STREAM, exist_ok=True); os.makedirs(ARCHIVE, exist_ok=True)
OUT = os.path.join(STREAM, 'woodland_ambience_loop.mp4')


def main():
    scene = av.Scene()
    writer = imageio.get_writer(OUT, fps=av.FPS, codec='libx264', quality=8,
                                pixelformat='yuv420p', macro_block_size=1,
                                ffmpeg_log_level='error')
    try:
        for i in range(av.N_FRAMES):
            fr = scene.game_backdrop_frame(i / av.FPS)
            writer.append_data(np.array(fr))
            if i % 60 == 0:
                print('backdrop', i, '/', av.N_FRAMES, flush=True)
    finally:
        writer.close()
    shutil.copy2(OUT, os.path.join(ARCHIVE, 'woodland_ambience_loop.mp4'))
    print('written', OUT, os.path.getsize(OUT))


if __name__ == '__main__':
    main()
