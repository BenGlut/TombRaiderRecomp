#!/usr/bin/env python3
"""take.py <folder> [stills]: the take of the site's film (rule C24). From New Game: a save state at the start of the Caves; 30 s of the level's own sound
(sound.wav); then from that state the same 15 s of play twice, by the same inputs: hd/ (HD textures, no dithering) and original/ (pack off, the
console's dithering), one picture for two VBlanks, 16:9 (the middle of the 4:3 picture, nothing stretched), the first 2 s after the load left out.
stills/ in HD: the title and three of the Caves. A second run, with `stills`: the screens before level 2, its start and under water there (memory writes,
a shortcut of the test; a new game, since that jump did not work after a state load), then every picture of both runs is framed and checked.
Run on a program with the debug tools: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh <build> tools/run/take.py <folder>."""
import collections, glob, math, os, re, shutil, struct, subprocess, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from rooms import Level

T = os.path.abspath(sys.argv[1]); STILLS = sys.argv[2:] == ['stills']; LARA, START, CURRENT = 0x80176844, (75264, 3072, 3584), 0x80087668
SOUND, PICTURES, AFTER_LOAD, SLOT = 1800, 450, 120, 1
for d in ('hd', 'original', 'stills'): os.makedirs(f'{T}/{d}', exist_ok=True)
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def heading(): return struct.unpack('<h', ram(LARA + 14, 2))[0]
def life(): return struct.unpack('<h', ram(LARA - 14, 2))[0]
def current(): return u32(CURRENT)
def poke(address, data):
    for i, v in enumerate(data): call('write_ram', addr=hex(address + i), val=hex(v))
def drawn(): return call('hd_textures').get('applied_draws', 0)

def size(path):
    with open(path, 'rb') as f: return struct.unpack('>II', f.read(24)[16:24])
def picture(path):
    """the game's picture at the internal resolution, whole (framed() cuts it at the end); False on a screen the engine cannot read (a film)"""
    if not call('screenshot_hires', path=path).get('ok'): return False
    d = open(path, 'rb').read(); i, chunks = 8, []                      # the engine writes its PNGs uncompressed: the same picture, deflated
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); chunks.append((k, d[i + 8:i + 8 + n])); i += 12 + n
    z = zlib.compress(zlib.decompress(b''.join(c for k, c in chunks if k == b'IDAT')), 1)
    with open(path, 'wb') as f:
        f.write(d[:8])
        for k, c in [x for x in chunks if x[0] not in (b'IDAT', b'IEND')] + [(b'IDAT', z), (b'IEND', b'')]:
            f.write(struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c)))
    return True
def framed():
    """every picture to 1280x720: the game shows its picture (364x240 here) as 4:3, so the middle three quarters of the rows are 16:9 of what a
    screen shows, and the width is then brought to that shape. The same for both passes."""
    by = collections.defaultdict(list)
    for p in sorted(glob.glob(f'{T}/*/*.png')):
        if size(p)[0] != 1280: by[size(p), os.path.basename(p).split('-')[0] in ('title', 'screen', 'loading')].append(p)
    for ((w, h), whole), files in by.items():
        high = 960 if whole else 720
        for i in range(0, len(files), 100):
            for op in (([] if whole else [['-c', str(h * 3 // 4), str(w)]]) + [['-z', str(high), '1280']]):
                subprocess.run(['sips', *op, *files[i:i + 100]], check=True, capture_output=True)
        say('framed', len(files), 'pictures from', f'{w}x{h}', 'to', '%dx%d' % size(files[0]))
        if size(files[0]) != (1280, high): fail('the framing did not give the expected size')
def still(name):
    ok = picture(f'{T}/stills/{name}.png'); say('still', name, 'taken' if ok else 'not readable', 'level', current()); return ok

def step(n):
    while n > 0:
        k = min(n, 200); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def state(op):
    """always 30 VBlanks after the request, so that both passes stand at the same place"""
    was = call('savestate_status').get('generation'); put(1)
    r = call('savestate', op=op, slot=SLOT)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(30); s = call('savestate_status')
    if s.get('generation') == was or s.get('pending') or not s.get('last_ok'): fail(f'state {op} not done: {s}')
    say(f'state {op}: done, life {life()}, Lara at {pos()}')

def walker(path):
    """(keys, VBlanks) for ever: Lara runs along the path, turns with it, jumps when a step stops her, comes back at its end"""
    i, way, halted, old = 1, 1, 0, None
    while True:
        x, y, z = pos()
        while 0 <= i < len(path) and math.hypot(path[i][0] - x, path[i][2] - z) < 900: i += way
        if not 0 <= i < len(path): way = -way; i += 2 * way
        tx, _, tz = path[i]
        err = (int(math.atan2(tx - x, tz - z) * 32768 / math.pi) - heading() + 32768) % 65536 - 32768
        turn = 'RIGHT' if err > 1500 else 'LEFT' if err < -1500 else ''
        yield (turn if abs(err) > 9000 else '+'.join(filter(None, ['UP', turn]))) or 'UP', 4
        halted = halted + 1 if old and math.hypot(x - old[0], z - old[2]) < 16 and abs(err) <= 9000 else 0; old = (x, y, z)
        if halted >= 10: yield 'UP+SQUARE', 30; yield 'UP', 20; halted = 0

level = Level(); sq = level.squares()                                  # the walk: to the farthest square that needs no climb
first = (START[0] // 1024, START[2] // 1024); seen = {(first, min(sq[first], key=lambda h: abs(h - START[1]))): 0}; todo = collections.deque(seen)
while todo:
    c = todo.popleft(); (gx, gz), y = c
    for nb in ((gx + 1, gz), (gx - 1, gz), (gx, gz + 1), (gx, gz - 1)):
        for h in sq.get(nb, ()):
            if -256 <= h - y <= 512 and (nb, h) not in seen: seen[nb, h] = seen[c] + 1; todo.append((nb, h))
(gx, gz), y = max(seen, key=seen.get)
path = level.path(START, (gx * 1024 + 512, y, gz * 1024 + 512), up=256, down=512)
if not path: fail('no walking path from the start')

def take():
    call('turbo', enabled=1)
    reach('title', lambda: current() == 20, keys='CROSS', limit=200, every=60, patience=300)
    call('turbo', enabled=0)
    for k in range(3): frames(300); still(f'title-{k}')
    call('turbo', enabled=1)
    reach('caves', lambda: pos() == START, keys='CROSS', limit=300, every=60, patience=300)
    call('turbo', enabled=0); frames(30)
    if not call('pause').get('ok'): fail('no pause: PSX_X_DEBUG_PAUSE=1 is missing')
    room0 = ram(LARA - 24, 2)
    def tap(): return call('audio_wav', path=f'{T}/one.wav', tap=0, start=-1, count=1)['tap_total']
    def audible(): return {t['name']: t['audible'] for t in call('audio_stats')['taps']}
    a0, s0, at, w = audible(), tap(), 0, walker(path)                       # the sound: walk, then guns drawn and fired, walk again
    plan = [(600, None), (0, ('TRIANGLE', 8)), (0, ('', 30)), (0, ('CROSS', 120)), (0, ('TRIANGLE', 8)), (SOUND, None)]
    for until, one in plan:
        while at < until or one:
            keys, n = one or next(w); n = min(n, SOUND - at); put(1, keys); step(n); at += n
            if one: break
    samples = tap() - s0; a1 = audible()
    r = call('audio_wav', path=f'{T}/sound.wav', tap=0, start=str(s0), count=str(samples))
    if not r.get('ok'): fail(f'no sound: {r}')
    os.remove(f'{T}/one.wav')
    say('sound:', samples, 'samples', {k: a1[k] - a0[k] for k in a1}, 'audible, life', life())

    # Back to the start (memory writes), then the state. The HD pass plays straight on: after a state load the engine no longer applies the pack until
    # the level sends its textures again. Only the original pass loads the state.
    for _ in range(4): poke(LARA, struct.pack('<iii', *START)); poke(LARA - 24, room0); poke(LARA + 14, b'\0\0'); poke(LARA - 14, struct.pack('<h', 1000))
    call('dithering', mode=0); put(1); step(120)
    def play(folder, keys, k):
        put(1, keys); step(2)
        if not picture(f'{T}/{folder}/f{k:04d}.png'): fail('no picture')
    state('save'); step(AFTER_LOAD); before = drawn(); done = []; w = walker(path)
    while len(done) < PICTURES:
        keys, n = next(w)
        for _ in range(n // 2):
            if len(done) == PICTURES: break
            play('hd', keys, len(done)); done.append((keys, pos(), life()))
            if len(done) == 10 and drawn() == before: fail('the HD pack replaces nothing')
            if done[-1][2] <= 0: fail('Lara died during the take')
    hd_draws = drawn() - before
    say('take, hd:', len(done), 'pictures, HD draws', hd_draws, 'end', pos(), 'life', life())
    state('load'); call('dithering', mode=1); call('hd_textures', replacements=0); step(AFTER_LOAD); before = drawn(); apart = 0
    for k, (keys, p, _) in enumerate(done):
        play('original', keys, k); apart += pos() != p
        if apart and k == 9: fail('the two passes part from the first pictures on')
    off_draws = drawn() - before
    say('take, original:', len(done), 'pictures, HD draws', off_draws, 'end', pos(), '- places that differ from the HD pass:', apart)
    if apart or not hd_draws or off_draws: fail('the two passes are not the same play with and without the pack')
    open(f'{T}/inputs.txt', 'w').write(''.join(f'2 {k or "-"}\n' for k, _, _ in done))
    for k, n in enumerate((60, 220, 400)): shutil.copy(f'{T}/hd/f{n:04d}.png', f'{T}/stills/caves-{k}.png')

def flicker():
    """the change from each picture to the next, at 160x90, in both passes: a texture that comes and goes would change the HD pass alone"""
    import tempfile
    steps = {}
    for name in ('hd', 'original'):
        out = tempfile.mkdtemp(); files = sorted(glob.glob(f'{T}/{name}/*.png'))
        for i in range(0, len(files), 100):
            subprocess.run(['sips', '-z', '90', '160', '-s', 'format', 'bmp', *files[i:i + 100], '--out', out], check=True, capture_output=True)
        pics = []
        for f in sorted(os.listdir(out)):
            d = open(f'{out}/{f}', 'rb').read(); pics.append(d[struct.unpack_from('<I', d, 10)[0]:])
        shutil.rmtree(out)
        steps[name] = [sum(map(lambda a, b: abs(a - b), p, q)) / len(p) for p, q in zip(pics, pics[1:])]
    more = max((a - b, k + 1) for k, (a, b) in enumerate(zip(steps['hd'], steps['original'])))
    say('flicker check: picture to picture, mean change hd %.2f original %.2f; the most HD changes beyond original: %.2f levels at f%04d' % (
        sum(steps['hd']) / len(steps['hd']), sum(steps['original']) / len(steps['original']), more[0], more[1]))

if not STILLS:
    take()
    framed(); flicker()
    m = call('dispatch_stats').get('miss_total')
    if m != 0: fail('code was called that nobody translated')
    print('TAKE OK'); sys.exit(0)
for f in glob.glob(f'{T}/stills/screen-*.png'): os.remove(f)
                                                                        # level 2: the level number set to the one before, Lara on the finish square
call('turbo', enabled=1); frames(1800)
reach('caves', lambda: pos() == START, keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(300)
if current() != 1: fail(f'not in the Caves: level {current()}')
# Lara's item is elsewhere in each level: the words that point at it here (the game's own pointers) are read again there
memory = ram(0x80000000, 0x200000)
pointers = [a for a in range(0x10000, 0x1FFFFC, 4) if struct.unpack_from('<I', memory, a)[0] == LARA - 48]
x, y, z, room = level.finish()[0]; poke(CURRENT, struct.pack('<i', 1))
for _ in range(4): poke(LARA, struct.pack('<iii', x, y, z)); poke(LARA - 24, struct.pack('<h', room))
for k in range(40):
    frames(420)
    if current() == 2: break
    still(f'screen-{k:02d}'); press('CROSS', hold=8, after=0)
else: fail(f'level 2 never came: {current()}')
for k in range(3): frames(120); still(f'loading-{k}')
call('turbo', enabled=1); frames(2400); call('turbo', enabled=0); frames(300)
before = drawn(); frames(120); still('level2-start'); say('level 2: HD draws over 2 s', drawn() - before)
memory = ram(0x80000000, 0x200000); items = []
for a in pointers:
    o = struct.unpack_from('<I', memory, a)[0] - 0x80000000            # Lara: object 0, alive
    if 0 <= o < 0x1FFF00 and o % 4 == 0 and struct.unpack_from('<h', memory, o + 12)[0] == 0 and 0 < struct.unpack_from('<h', memory, o + 34)[0] <= 1000: items.append(o)
if not items: fail(f'Lara not found in level 2 ({len(pointers)} pointers)')
LARA = 0x80000000 + max(set(items), key=items.count) + 48
say('Lara in level 2:', hex(LARA), pos(), 'life', life(), 'from', len(items), 'pointers')
two = Level('PSXDATA/LEVEL2.PSX')
wet = sorted(((fl - ce, r, k) for r, (x, z, nz, nx, sec) in enumerate(two.rooms) if two.water[r] for k, (_, _, below, fl, _, ce) in enumerate(sec)
              if below == 255 and fl != -127 and ce != -127 and 0 < k // nz < nx - 1 and 0 < k % nz < nz - 1), reverse=True)
say('water rooms of level 2:', sum(two.water), 'squares', len(wet))
if not wet: fail('no water in level 2')
for n, (deep, r, k) in enumerate([wet[0], wet[len(wet) // 3], wet[len(wet) // 2]]):
    x, z, nz, nx, sec = two.rooms[r]; spot = (x + k // nz * 1024 + 512, sec[k][3] * 256 - 300, z + k % nz * 1024 + 512)
    for _ in range(4): poke(LARA, struct.pack('<iii', *spot)); poke(LARA - 24, struct.pack('<h', r))
    frames(150); put(1, 'CROSS'); frames(40); put(1); frames(20)        # one swim stroke, so that she is seen swimming
    for j in range(3): still(f'water-{n}-{j}'); frames(20)
    say('under water at', pos(), 'life', life())
    if math.hypot(pos()[0] - spot[0], pos()[2] - spot[2]) > 3000 or life() <= 0: fail(f'Lara is not in the water: {pos()}')
m = call('dispatch_stats').get('miss_total')
log = open(f'{T}/take.log').read(); hd_draws = int(re.search(r'take, hd: 450 pictures, HD draws (\d+)', log).group(1)); heard = re.search(r'sound: (\d+) samples (\{.*?\}) audible', log)
open(f'{T}/take.txt', 'w').write(f'''Tomb Raider (USA, SLUS-00152), version of this project's kit, built from it on macOS with the debug tools; take of rule C24
pictures: hd/ and original/ f0000.png to f{PICTURES - 1:04d}.png, 29.97 a second (one for two VBlanks), internal resolution 4x (1456x960 shown as 4:3): its middle 16:9, 1280x720
hd: HD textures on ({hd_draws} draws replaced), dithering off; original: pack off, the console's dithering; same save state, same inputs (inputs.txt), same places
sound: sound.wav, 44100 Hz stereo, {heard.group(1)} samples from the start of the Caves; audible by tap: {heard.group(2)}
how it was played: by a script, not a person; level 2 and the water reached by memory writes (stills only); unknown dispatches in the stills run {m}
''')
framed(); flicker()
if m != 0: fail('code was called that nobody translated')
print('TAKE OK')
