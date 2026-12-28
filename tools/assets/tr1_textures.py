"""tr1_textures.py: the textures of Tomb Raider (PlayStation, 1996), read from the player's own disc. Python 3, standard library only.

A level file PSXDATA/*.PSX holds its sound bank, then 13 texture pages of 256 x 256 dots in 16 colours, stored as the game sends them to the video
memory (64 x 256 words), then 1024 palettes of 16 colours, then, among the level's data, two tables of 16-byte records:
  a face of the level or of a model: (u0 v0, palette) (u1 v1, page) (u2 v2, -) (u3 v3, kind); a triangle's fourth pair means nothing,
  a sprite:                          (left top right bottom, four s16) (palette, page) (u0 v0 u1 v1)."""
import collections, os, struct
from xxh3 import xxh3

class Disc:
    """the files of a raw disc image (2352 bytes a sector): a .cue or its data track"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            import re
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'FILE\s+"([^"]+)"', f.read())
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a disc image this tool can read: ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * 2352); s = self.f.read(2352); o = 24 if s[15:16] == b'\x02' else 16
        return s[o:o + 2048]
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                if name not in (b'\x00', b'\x01'):
                    at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 4: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path):
        lba, size = self.files[path]
        return b''.join(self.sector(lba + n) for n in range((size + 2047) // 2048))[:size]

PAGE = 32768
def parts(data):
    """-> (13 pages, the 1024 palettes, where the level's data starts), or None when this is not a level file"""
    if len(data) < 64 or data[4:8] != b'pBAV': return None
    p = 4 + struct.unpack_from('<I', data, 0)[0]
    if p + 4 > len(data): return None
    tex = p + 4 + struct.unpack_from('<I', data, p)[0]; clut = tex + 13 * PAGE; end = clut + 1024 * 32
    if end > len(data): return None
    return [data[tex + i * PAGE:tex + (i + 1) * PAGE] for i in range(13)], data[clut:end], end

def face(d, o):
    clut, = struct.unpack_from('<H', d, o + 2); page, = struct.unpack_from('<H', d, o + 6); kind, = struct.unpack_from('<H', d, o + 14)
    if page >= 13 or clut >= 1024 or kind > 1: return None
    us = d[o], d[o + 4], d[o + 8], d[o + 12]; vs = d[o + 1], d[o + 5], d[o + 9], d[o + 13]
    if len(set(zip(us[:3], vs[:3]))) < 3: return None
    n = 3 if (us[3], vs[3]) == (0, 0) and min(us[:3]) > 1 else 4      # a triangle's fourth pair is empty
    return page, clut, [(min(us[:n]), min(vs[:n]), max(us[:n]), max(vs[:n]))]

def sprite(d, o):
    l, t, r, b, clut, page = struct.unpack_from('<hhhhHH', d, o)
    u0, v0, u1, v1 = d[o + 12:o + 16]
    if page >= 13 or clut >= 1024 or not (l < r and t < b and u0 < u1 and v0 < v1) or r - l > 1024 or b - t > 1024: return None
    return page, clut, [(u0, v0, u1, v1)]

def tables(d, start, parse, least):
    """every record of the runs of at least `least` records that parse: the tables have no fixed place"""
    for phase in range(0, 16, 2):
        run = []
        for o in range(start + phase, len(d) - 15, 16):
            r = parse(d, o)
            if r: run.append(r)
            else:
                if len(run) >= least: yield from run
                run = []
        if len(run) >= least: yield from run

def textures(disc, progress=lambda done, total: None):
    """-> {name under which the engine asks for it: (width, height, see-through, 15-bit colours)}; a colour of 0 is a hole"""
    files = sorted(p for p in disc.files if p.upper().startswith('PSXDATA/') and p.upper().endswith('.PSX'))
    out = {}; seen = set()
    for i, path in enumerate(files):
        progress(i, len(files)); data = disc.read(path); got = parts(data)
        if not got: continue
        pages, cluts, start = got
        hashes = ['%016X' % xxh3(p) for p in pages]; words = [struct.unpack('<%dH' % (PAGE // 2), p) for p in pages]
        for parse, least in ((face, 40), (sprite, 12)):
            for page, clut, boxes in tables(data, start, parse, least):
                for u0, v0, u1, v1 in boxes:
                    x = u0 // 4 * 4; w = (u1 // 4 + 1) * 4 - x; y = v0; h = v1 + 1 - y
                    if w < 4 or h < 2: continue
                    pal = struct.unpack_from('<16H', cluts, clut * 32)
                    at = hashes[page], cluts[clut * 32:clut * 32 + 32], x, y, w, h
                    if at in seen: continue
                    seen.add(at); m = words[page]
                    index = [m[(y + j) * 64 + (x + k) // 4] >> ((x + k) % 4 * 4) & 15 for j in range(h) for k in range(w)]
                    high = max(index); semi = False             # the face, not the palette, says see-through: the ordinary name serves both
                    name = 'texupload-P4-%s-%016X-64x256-%d-%d-%dx%d-P0-%d.png' % (hashes[page], xxh3(cluts[clut * 32:clut * 32 + 2 * (high + 1)]), x, y, w, h, high)
                    colours = [0 if pal[v] == 0 else pal[v] & 0x7fff or 0x8000 for v in index]
                    if any(colours): out[name] = w, h, semi, colours
    return out
