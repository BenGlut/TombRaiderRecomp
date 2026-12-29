#!/usr/bin/env python3
"""rooms.py [level file]: the rooms of a level read from the player's disc: where the floor is, where the level ends, and a walking path between
two places (sectors of 1024 units; y grows downwards). The layout was checked on LEVEL1: 38 rooms, no mismatch in their sizes.
Used by film.py (waypoints) and end.py (the finish square). Run alone: the finish squares and the path from the start to them."""
import collections, glob, os, struct, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'assets'))
import tr1_textures as t

class Level:
    def __init__(self, name='PSXDATA/LEVEL1.PSX'):
        data = t.Disc(glob.glob(f'{ROOT}/ISO/*.cue')[0]).read(name); start = t.parts(data)[2]
        u16 = lambda o: struct.unpack_from('<H', data, o)[0]; u32 = lambda o: struct.unpack_from('<I', data, o)[0]
        def header(o):
            x, z, yb, yt = struct.unpack_from('<iiii', data, o)
            return x % 1024 == 0 and z % 1024 == 0 and 0 <= x < 200000 and 0 <= z < 200000 and yb % 256 == 0 and yt % 256 == 0 and yt < yb and 0 < u32(o + 16) < 30000
        self.rooms = []; self.water = []; o = start + 6; n = u16(start + 4)
        for i in range(n):                                  # header, mesh words, portals of 32 bytes, sectors of 8; lights and statics follow
            x, z = struct.unpack_from('<ii', data, o); p = o + 20 + u32(o + 16) * 2; q = p + 2 + u16(p) * 32; nz, nx = u16(q), u16(q + 2)
            sec = [struct.unpack_from('<HHBbBb', data, q + 4 + 8 * k) for k in range(nz * nx)]; end = q + 4 + 8 * nz * nx
            self.rooms.append((x, z, nz, nx, sec))
            w = end + 2; w += 2 + 20 * u16(w); w += 2 + 20 * u16(w)      # ambient, lights, statics, alternate room, flags
            self.water.append(bool(u16(w + 2) & 1))
            if i < n - 1:
                o = end
                while not header(o): o += 2
        q = end + 2; q += 2 + 20 * u16(q); q += 2 + 20 * u16(q) + 4
        self.floor = [u16(q + 4 + 2 * i) for i in range(u32(q))]

    def data(self, i):
        """the floor data at index i -> [(function, words)]; a trigger's words are [(action, parameter)]"""
        out = []
        while i:
            w = self.floor[i]; i += 1; f = w & 0x1F
            if f in (1, 2, 3): out.append((f, [self.floor[i]])); i += 1
            elif f == 4:
                i += 1; acts = []
                while True:
                    a = self.floor[i]; i += 1; kind = (a >> 10) & 0x1F; acts.append((kind, a & 0x3FF))
                    if kind == 1: a = self.floor[i]; i += 1          # a camera takes a second word
                    if a & 0x8000: break
                out.append((4, acts))
            if w & 0x8000: break
        return out

    def squares(self):
        """(gx, gz) -> {floor height: room}: every square one can stand on; a square that only leads to another room is left to that room"""
        out = collections.defaultdict(dict)
        for r, (x, z, nz, nx, sec) in enumerate(self.rooms):
            for k, (fd, _, below, floor, _, _) in enumerate(sec):
                if floor == -127 or any(f == 1 for f, _ in self.data(fd)): continue
                gx, gz = x // 1024 + k // nz, z // 1024 + k % nz; at = r
                while below != 255:                                   # a hole in this room's floor: the floor is that of the room below
                    at = below; bx, bz, bnz, bnx, bsec = self.rooms[at]; _, _, below, floor, _, _ = bsec[(gx - bx // 1024) * bnz + gz - bz // 1024]
                if floor != -127: out[gx, gz][floor * 256] = at
        return out

    def finish(self):
        """[(x, y, z, room)] of the squares whose trigger ends the level"""
        out = []
        for r, (x, z, nz, nx, sec) in enumerate(self.rooms):
            for k, (fd, _, _, floor, _, _) in enumerate(sec):
                if any(f == 4 and any(a == 7 for a, _ in w) for f, w in self.data(fd)): out.append((x + k // nz * 1024 + 512, floor * 256, z + k % nz * 1024 + 512, r))
        return out

    def path(self, a, b, up=256, down=1024):
        """[(x, y, z)] middles of the squares to walk from a (x, y, z) to b, no step higher than `up`, no drop deeper than `down`"""
        sq = self.squares(); near = lambda p: ((p[0] // 1024, p[2] // 1024), min(sq[p[0] // 1024, p[2] // 1024], key=lambda h: abs(h - p[1])))
        first, last = near(a), near(b); came = {first: None}; todo = collections.deque([first])
        while todo:
            c = todo.popleft()
            if c == last: break
            (gx, gz), y = c
            for next_ in ((gx + 1, gz), (gx - 1, gz), (gx, gz + 1), (gx, gz - 1)):
                for h in sq.get(next_, ()):
                    if -up <= h - y <= down and (next_, h) not in came: came[next_, h] = c; todo.append((next_, h))
        if last not in came: return None
        out = []
        while last: (gx, gz), y = last; out.append((gx * 1024 + 512, y, gz * 1024 + 512)); last = came[last]
        return out[::-1]

if __name__ == '__main__':
    L = Level(*sys.argv[1:]); start = (75264, 3072, 3584)
    for x, y, z, r in L.finish():
        p = L.path(start, (x, y, z)); print('finish', (x, y, z), 'room', r, 'walking path:', len(p) if p else None)
    p = L.path(start, (8704, 3840, 68096))
    print('to the save crystal:', len(p) if p else None, p and p[:40])
