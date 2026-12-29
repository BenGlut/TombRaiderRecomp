#!/usr/bin/env python3
"""artmean.py <disc.cue> <pack replacements dir>: do the pack's pictures keep the brightness of the disc's colours? Prints, for the textures of the
ordinary palettes and of the underwater ones (the second half), the mean of the made picture over the mean of the source, per channel."""
import os, sys, glob, struct, zlib, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import tr1_textures as t
from xxh3 import xxh3

def load(path):
    d = open(path, 'rb').read(); i = 8; idat = b''
    while i < len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]; kind = d[i + 4:i + 8]
        if kind == b'IHDR': w, h, depth, colour = struct.unpack('>IIBB', d[i + 8:i + 18])
        if kind == b'IDAT': idat += d[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat); bpp = {2: 3, 6: 4}[colour]; s = w * bpp; prev = bytearray(s); out = bytearray(); k = 0
    for y in range(h):
        f = raw[k]; line = bytearray(raw[k + 1:k + 1 + s]); k += s + 1
        for x in range(s):
            a = line[x - bpp] if x >= bpp else 0; b = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                q = a + b - c; pa, pb, pc = abs(q - a), abs(q - b), abs(q - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out += line; prev = line
    return bpp, out

disc = t.Disc(sys.argv[1]); water = set()
for path in disc.files:
    if path.upper().startswith('PSXDATA/') and path.upper().endswith('.PSX'):
        got = t.parts(disc.read(path))
        if got:
            for c in range(512, 1024):
                for n in range(1, 17): water.add('%016X' % xxh3(got[1][c * 32:c * 32 + 2 * n]))
found = t.textures(disc); random.seed(1)
names = sorted(n for n in found if n.startswith('texupload-P4') and os.path.exists(os.path.join(sys.argv[2], n)))
for label, group in (('ordinary', [n for n in names if n.split('-')[3] not in water]), ('underwater', [n for n in names if n.split('-')[3] in water])):
    made = [0, 0, 0]; source = [0, 0, 0]
    for n in random.sample(group, min(150, len(group))):
        colours = [c for c in found[n][3] if c]; bpp, px = load(os.path.join(sys.argv[2], n)); seen = [i for i in range(0, len(px), bpp) if bpp == 3 or px[i + 3]]
        if not colours or not seen: continue
        for k, shift in enumerate((0, 5, 10)):
            source[k] += sum((c >> shift & 31) << 3 | (c >> shift & 31) >> 2 for c in colours) / len(colours)
            made[k] += sum(px[i + k] for i in seen) / len(seen)
    print(label, len(group), 'textures; made / source per channel', [round(m / max(s, 1), 3) for m, s in zip(made, source)], 'source means', [round(s / 150, 1) for s in source])
