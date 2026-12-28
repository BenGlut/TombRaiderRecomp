#!/usr/bin/env python3
"""media.py: the README's pictures, from a take of tools/run/film.py and from stills of the running game. Needs a Python with Pillow.
  media.py hero  <frames folder> <first>    docs/readme/hero.webp: 6 s from picture <first>, 15 a second, 760 wide
  media.py still <picture> <name>           docs/screenshots/<name>.jpg, 960 wide, 4:3
  media.py mp4   <take folder>              <take>/take.mp4: every picture of the game at 30000/1001 a second with the sound (ffmpeg)"""
import os, subprocess, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def four_by_three(p):
    from PIL import Image
    im = Image.open(p).convert('RGB'); return im.resize((im.width, im.width * 3 // 4), Image.LANCZOS)
a = sys.argv[1:]
if len(a) == 3 and a[0] == 'hero':
    from PIL import Image
    out = [four_by_three(f'{a[1]}/f{i:04d}.png').resize((760, 570), Image.LANCZOS) for i in range(int(a[2]), int(a[2]) + 180, 2)]
    os.makedirs(f'{W}/docs/readme', exist_ok=True); p = f'{W}/docs/readme/hero.webp'
    out[0].save(p, save_all=True, append_images=out[1:], duration=67, loop=0, quality=60, method=4); print(p, os.path.getsize(p) // 1024, 'KB')
elif len(a) == 3 and a[0] == 'still':
    from PIL import Image
    os.makedirs(f'{W}/docs/screenshots', exist_ok=True); p = f'{W}/docs/screenshots/{a[2]}.jpg'
    four_by_three(a[1]).resize((960, 720), Image.LANCZOS).save(p, quality=84); print(p, os.path.getsize(p) // 1024, 'KB')
elif len(a) == 2 and a[0] == 'mp4':
    take = a[1]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30000/1001', '-i', f'{take}/frames/f%04d.png', '-i', f'{take}/sound.wav',
                    '-vf', 'scale=1280:960:flags=lanczos,setsar=1', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{take}/take.mp4'], check=True)
    print(f'{take}/take.mp4')
else: sys.exit(__doc__)
