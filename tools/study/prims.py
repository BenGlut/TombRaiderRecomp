#!/usr/bin/env python3
"""prims.py <ram dump> [level file]: the textured polygons waiting in memory, and which of them the HD pack's table of the level knows.
For the pack's coverage: says whether a miss is an unknown palette, a rectangle too small, or a picture that is not from the level's pages."""
import collections, glob, os, struct, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'assets'))
import tr1_textures as t

ram = open(sys.argv[1], 'rb').read(); level = sys.argv[2] if len(sys.argv) > 2 else 'PSXDATA/LEVEL1.PSX'
disc = t.Disc(glob.glob(os.path.join(ROOT, 'ISO', '*.cue'))[0]); data = disc.read(level); pages, cluts, start = t.parts(data)
table = collections.defaultdict(list)
for parse, least in ((t.face, 40), (t.sprite, 12)):
    for page, clut, boxes in t.tables(data, start, parse, least):
        table[page, clut] += boxes
PLACE = {(448 + 64 * k, 0): k for k in range(9)}; PLACE.update({(384, 256): 9, (448, 256): 10})
# command byte -> (words in the packet, place of each texture coordinate after the tag)
KINDS = {0x24: (7, (2, 4, 6)), 0x2c: (9, (2, 4, 6, 8)), 0x34: (9, (2, 5, 8)), 0x3c: (12, (2, 5, 8, 11))}
W = struct.unpack('<%dI' % (len(ram) // 4), ram)
seen = collections.Counter(); ex = collections.defaultdict(collections.Counter)
for i in range(0x4000, len(W) - 13):
    kind = KINDS.get((W[i + 1] >> 24) & 0xfc)
    if not kind or W[i] >> 24 != kind[0] or not (W[i] & 0xffffff) < 0x200000 and W[i] & 0xffffff != 0xffffff: continue
    n, at = kind; uv = [(W[i + 1 + k] & 255, W[i + 1 + k] >> 8 & 255) for k in at]
    clut, tpage = W[i + 1 + at[0]] >> 16, W[i + 1 + at[1]] >> 16
    if tpage & 0xf800: continue
    x, y, depth = (tpage & 15) * 64, (tpage >> 4 & 1) * 256, tpage >> 7 & 3
    cx, cy = (clut & 63) * 16, clut >> 6
    page = PLACE.get((x, y))
    if page is None or depth: k = f'not a level page (x {x}, y {y}, depth {depth})'
    elif not 384 <= cx < 448: k = f'palette outside the level palettes'
    else:
        c = cy * 4 + (cx - 384) // 16
        box = min(u for u, v in uv), min(v for u, v in uv), max(u for u, v in uv), max(v for u, v in uv)
        have = table.get((page, c))
        if not have: k = 'palette not in the table'
        elif any(a <= box[0] and b <= box[1] and d >= box[2] and e >= box[3] for a, b, d, e in have): k = 'inside one rectangle'
        elif any(a <= box[2] and b <= box[3] and d >= box[0] and e >= box[1] for a, b, d, e in have): k = 'over several rectangles'
        else: k = 'no rectangle there'
        if k != 'inside one rectangle': ex[k][page, c, box] += 1
    seen[k] += 1
total = sum(seen.values()); print(total, 'textured polygons')
for k, v in seen.most_common(): print(f'{v:6d} {100 * v / max(total, 1):5.1f} %  {k}')
for k, c in ex.items(): print(k, c.most_common(5))
