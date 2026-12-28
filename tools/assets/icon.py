#!/usr/bin/env python3
"""icon.py: our own icon (a stepped temple and a blue crystal, nothing from the game) -> assets/psxrecomp.png, .ico and docs/logo.svg.
The file names are those the build and the kits expect."""
import os, struct, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BACK = '#1c1a24'
SHAPES = [('#6b4a2e', [(64, 440), (64, 384), (128, 384), (128, 320), (176, 320), (176, 256), (336, 256), (336, 320), (384, 320), (384, 384), (448, 384), (448, 440)]),
          ('#8d6640', [(176, 256), (336, 256), (336, 276), (176, 276)]), ('#8d6640', [(128, 320), (384, 320), (384, 338), (128, 338)]),
          ('#8d6640', [(64, 384), (448, 384), (448, 402), (64, 402)]),
          ('#0e0c14', [(220, 440), (220, 340), (256, 310), (292, 340), (292, 440)]),
          ('#2f9fe0', [(256, 56), (312, 140), (256, 232), (200, 140)]), ('#7fd4ff', [(256, 56), (256, 232), (200, 140)]),
          ('#d6f3ff', [(256, 56), (256, 140), (200, 140)]), ('#1d6fb0', [(256, 140), (312, 140), (256, 232)])]

def inside(x, y, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay): hit = not hit
    return hit

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def draw(size, over=3):
    R = 96; n = size * over; k = 512 / n; rows = []
    big = bytearray(n * n * 4)
    for j in range(n):
        y = (j + .5) * k
        for i in range(n):
            x = (i + .5) * k
            dx, dy = max(R - x, x - (512 - R), 0), max(R - y, y - (512 - R), 0)
            if dx * dx + dy * dy <= R * R: big[(j * n + i) * 4:(j * n + i) * 4 + 4] = bytes(rgb(BACK) + (255,))
    for colour, poly in SHAPES:
        c = bytes(rgb(colour) + (255,)); xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        for j in range(int(min(ys) / k), int(max(ys) / k) + 1):
            for i in range(int(min(xs) / k), int(max(xs) / k) + 1):
                if i < n and j < n and inside((i + .5) * k, (j + .5) * k, poly): big[(j * n + i) * 4:(j * n + i) * 4 + 4] = c
    for y in range(size):
        row = bytearray()
        for x in range(size):
            px = [big[((y * over + v) * n + x * over + u) * 4:((y * over + v) * n + x * over + u) * 4 + 4] for v in range(over) for u in range(over)]
            a = sum(p[3] for p in px)
            row += bytes([sum(p[c] * p[3] for p in px) // a if a else 0 for c in range(3)] + [a // len(px)])
        rows.append(bytes(row))
    return rows

def png(size):
    chunk = lambda k, c: struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(b'\0' + r for r in draw(size)), 9)) + chunk(b'IEND', b'')

open(f'{W}/assets/psxrecomp.png', 'wb').write(png(512))
sizes = (16, 32, 48, 64, 128, 256); images = [png(s) for s in sizes]; at = 6 + 16 * len(sizes); head = struct.pack('<HHH', 0, 1, len(sizes))
for s, d in zip(sizes, images): head += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(d), at); at += len(d)
open(f'{W}/assets/psxrecomp.ico', 'wb').write(head + b''.join(images))
os.makedirs(f'{W}/docs', exist_ok=True)
shapes = ''.join('<polygon fill="%s" points="%s"/>' % (c, ' '.join(f'{x},{y}' for x, y in p)) for c, p in SHAPES)
open(f'{W}/docs/logo.svg', 'w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="128" viewBox="0 0 640 128" role="img" aria-label="Tomb Raider Recompiled">
  <rect width="640" height="128" rx="24" fill="{BACK}"/>
  <g transform="translate(16 16) scale(0.1875)"><rect width="512" height="512" rx="96" fill="{BACK}"/>{shapes}</g>
  <text x="136" y="60" font-family="Helvetica, Arial, sans-serif" font-size="38" font-weight="700" fill="#e9dcc4">TOMB RAIDER</text>
  <text x="136" y="100" font-family="Helvetica, Arial, sans-serif" font-size="30" fill="#7fd4ff">recompiled</text>
</svg>
''')
