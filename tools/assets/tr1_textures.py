"""tr1_textures.py: the textures of Tomb Raider (PlayStation, 1996), read from the player's own disc. Python 3, standard library only.

A level file PSXDATA/*.PSX holds its sound bank (none in a cut scene), then 13 texture pages of 256 x 256 dots in 16 colours, stored as the game sends them to the video
memory (64 x 256 words), then 1024 palettes of 16 colours (the second half is the first one as seen under water), then, among the level's data, two tables of 16-byte records:
  a face of the level or of a model: (u0 v0, palette) (u1 v1, page) (u2 v2, -) (u3 v3, kind: opaque, holes or added light); a triangle's fourth pair means nothing,
  a sprite:                          (left top right bottom, four s16) (palette, page) (u0 v0 u1 v1).
The full screens DELDATA/*.RAW are packed (rnc.py), 384 x 256 dots of 15 bits. The game sends them to the video memory from their 9th line on,
followed by 8 empty lines, and draws them as a texture of 16 bits (seen on the title)."""
import collections, os, struct
from xxh3 import xxh3
import rnc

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
    if len(data) < 64 or not (data[4:8] == b'pBAV' or data[:8] == bytes(8)): return None    # a cut scene has no sound bank
    p = 4 + struct.unpack_from('<I', data, 0)[0]
    if p + 4 > len(data): return None
    tex = p + 4 + struct.unpack_from('<I', data, p)[0]; clut = tex + 13 * PAGE; end = clut + 1024 * 32
    if end > len(data): return None
    return [data[tex + i * PAGE:tex + (i + 1) * PAGE] for i in range(13)], data[clut:end], end

# Palettes the game changes before it draws with them (the water's bubble and tints): entries that the picture does not use differ from the disc's, so the
# engine asks under another palette hash. Each line: that hash, then one place of the disc drawn with it (page, left, top, width, height, lowest and highest
# entry used, palette number). Every rectangle with the same colours gets the name too.
RUNTIME = (('F5DBE8593CB47C95', '006464002B203BE3', 16, 176, 16, 16, 1, 15, 88),
           ('045E5E3EF861E245', '238719670DF9243E', 184, 112, 56, 55, 4, 15, 86),
           ('AFB6523D2114E034', '23CE0376A5C55B21', 0, 120, 40, 32, 1, 6, 582),
           ('C3DAED524E68AA9A', '34AEF7400255A120', 152, 128, 40, 24, 4, 12, 548),
           ('B0DD7EF86F4F71F4', 'B6F7F51EA9DB48EB', 0, 16, 16, 16, 4, 14, 519))

def shaped(d, o):
    """could this be a face? A face of one colour (all its corners on one dot) is, and draws nothing from the pack"""
    clut, = struct.unpack_from('<H', d, o + 2); page, = struct.unpack_from('<H', d, o + 6); kind, = struct.unpack_from('<H', d, o + 14)
    return page < 13 and clut < 1024 and kind <= 2

def face(d, o):
    if not shaped(d, o): return None
    clut, = struct.unpack_from('<H', d, o + 2); page, = struct.unpack_from('<H', d, o + 6)
    us = d[o], d[o + 4], d[o + 8], d[o + 12]; vs = d[o + 1], d[o + 5], d[o + 9], d[o + 13]
    if len(set(zip(us[:3], vs[:3]))) < 3: return None
    n = 3 if (us[3], vs[3]) == (0, 0) and min(us[:3]) > 1 else 4      # a triangle's fourth pair is empty
    return page, clut, [(min(us[:n]), min(vs[:n]), max(us[:n]), max(vs[:n]))]

def sprite(d, o):
    l, t, r, b, clut, page = struct.unpack_from('<hhhhHH', d, o)
    u0, v0, u1, v1 = d[o + 12:o + 16]
    if page >= 13 or clut >= 1024 or not (l < r and t < b and u0 < u1 and v0 < v1) or r - l > 1024 or b - t > 1024: return None
    return page, clut, [(u0, v0, u1, v1)]

def tables(d, start, parse, least, between=None):
    """every record of the runs with at least `least` records that parse: the tables have no fixed place. `between` tells the records that do not parse
    but do not end a run: a table of faces opens with hundreds of faces of one colour, mixed with the walls' own"""
    for phase in range(0, 16, 2):
        run = []
        for o in range(start + phase, len(d) - 15, 16):
            r = parse(d, o)
            if r: run.append(r)
            elif not (between and between(d, o)):
                if len(run) >= least: yield from run
                run = []
        if len(run) >= least: yield from run

def fewer(colours, most=255):
    """the same picture in at most `most` colours besides the holes (0): median cut over its 15-bit colours, what the pack's passes can take"""
    count = collections.Counter(c for c in colours if c)
    if len(count) <= most: return colours
    boxes = [list(count)]
    def spread(box): return max((max(c >> s & 31 for c in box) - min(c >> s & 31 for c in box), s) for s in (0, 5, 10))
    while len(boxes) < most:
        box = max((b for b in boxes if len(b) > 1), key=lambda b: spread(b)[0] * sum(count[c] for c in b) ** 0.5)
        s = spread(box)[1]; box.sort(key=lambda c: c >> s & 31); half = sum(count[c] for c in box) / 2; n = cut = 0
        while n < half and cut < len(box) - 1: n += count[box[cut]]; cut += 1
        boxes.remove(box); boxes += [box[:cut], box[cut:]]
    to = {0: 0}
    for box in boxes:
        total = sum(count[c] for c in box)
        r, g, b = (round(sum((c >> s & 31) * count[c] for c in box) / total) for s in (0, 5, 10))
        one = r | g << 5 | b << 10 or 0x8000
        for c in box: to[c] = one
    return [to[c] for c in colours]

def screens(disc):
    """-> {name: (width, height, see-through, 15-bit colours)} for the full screens; a colour of 0 is a hole"""
    out = {}
    for path in sorted(disc.files):
        if not (path.upper().startswith('DELDATA/') and path.upper().endswith('.RAW')): continue
        try: data = rnc.unpack(disc.read(path))
        except ValueError: continue
        if len(data) != 384 * 256 * 2: continue
        sent = data[8 * 768:] + bytes(8 * 768)
        colours = [0 if v == 0 else v & 0x7fff or 0x8000 for v in struct.unpack('<%dH' % (384 * 256), sent)]
        name = 'texupload-C16-%016X-384x256-%%d-0-%%dx256.png' % xxh3(sent); colours = fewer(colours)
        out[name % (0, 384)] = 384, 256, False, colours
        # the game draws it in two pieces, 256 and 128 dots wide: the engine takes the whole for the first only, so the second has its own name
        out[name % (256, 128)] = 128, 256, False, [c for y in range(256) for c in colours[y * 384 + 256:y * 384 + 384]]
    return out

def textures(disc, progress=lambda done, total: None):
    """-> {name under which the engine asks for it: (width, height, see-through, 15-bit colours)}; a colour of 0 is a hole"""
    files = sorted(p for p in disc.files if p.upper().startswith('PSXDATA/') and p.upper().endswith('.PSX'))
    out = {}; seen = set(); near = []; wanted = {}; ranges = {r[6:8] for r in RUNTIME}
    for i, path in enumerate(files):
        progress(i, len(files)); data = disc.read(path); got = parts(data)
        if not got: continue
        pages, cluts, start = got
        hashes = ['%016X' % xxh3(p) for p in pages]; words = [struct.unpack('<%dH' % (PAGE // 2), p) for p in pages]
        for ref, page_hash, x, y, w, h, low, high, clut in RUNTIME:
            if page_hash in hashes and ref not in wanted:
                m = words[hashes.index(page_hash)]; pal = struct.unpack_from('<16H', cluts, clut * 32)
                wanted[ref] = low, high, {v: pal[v] for j in range(h) for k in range(w) for v in [m[(y + j) * 64 + (x + k) // 4] >> ((x + k) % 4 * 4) & 15]}
        # the title's level file holds the passport and the menus: its tables of faces are short
        for parse, least, between in ((face, 12 if path.upper().endswith('/TITLE.PSX') else 40, shaped), (sprite, 12, None)):
            for page, clut, boxes in tables(data, start, parse, least, between):
                # under water the game takes the palette 512 further on, the same colours tinted: both are textures to it
                for clut, (u0, v0, u1, v1) in ((c, box) for c in ((clut, clut + 512) if clut < 512 else (clut,)) for box in boxes):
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
                    if any(colours):
                        out[name] = w, h, semi, colours
                        if (min(index), high) in ranges: near.append((hashes[page], x, y, w, h, min(index), high, index, pal, colours))
    for page_hash, x, y, w, h, low, high, index, pal, colours in near:
        for ref, (ref_low, ref_high, entries) in wanted.items():
            if (low, high) == (ref_low, ref_high) and all(v in entries and (entries[v] == 0) == (pal[v] == 0) and entries[v] & 0x7fff == pal[v] & 0x7fff for v in set(index)):
                out['texupload-P4-%s-%s-64x256-%d-%d-%dx%d-P%d-%d.png' % (page_hash, ref, x, y, w, h, low, high)] = w, h, False, colours
    out.update(screens(disc))
    return out
