#!/usr/bin/env python3
"""film.py <folder>: about 30 seconds in the Caves: Lara runs through the first rooms (waypoints from tools/run/rooms.py), draws her guns, fires,
jumps. Every picture the game makes (one for two VBlanks, frames/f0000.png and up), the game's sound (sound.wav), inputs.txt, take.txt.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder>   (the sound dump needs a measure program)
One play, from New Game, step by step: the walker reads Lara's place between two steps, a picture is taken every second VBlank, the sound of those
same VBlanks is dumped at the end. No save state: after a state load the engine no longer applies the HD pack until the level loads again."""
import collections, math, os, struct, sys, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from rooms import Level

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True)
NEED = 1800; SHOTS = NEED // 2; LARA = 0x80176844; START = (75264, 3072, 3584)
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def heading(): return struct.unpack('<h', ram(LARA + 14, 2))[0]

# the waypoints: the walk from the start to the farthest square that needs no climb
level = Level(); sq = level.squares()
first = (START[0] // 1024, START[2] // 1024); seen = {(first, min(sq[first], key=lambda h: abs(h - START[1]))): 0}; todo = collections.deque(seen)
while todo:
    c = todo.popleft(); (gx, gz), y = c
    for nb in ((gx + 1, gz), (gx - 1, gz), (gx, gz + 1), (gx, gz - 1)):
        for h in sq.get(nb, ()):
            if -256 <= h - y <= 512 and (nb, h) not in seen: seen[nb, h] = seen[c] + 1; todo.append((nb, h))
(gx, gz), y = max(seen, key=seen.get)
path = level.path(START, (gx * 1024 + 512, y, gz * 1024 + 512), up=256, down=512)
if not path: fail('no walking path from the start')
say('path', len(path), 'squares, to', path[-1])

call('turbo', enabled=1); frames(1800)
reach('caves', lambda: pos() == START, keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(600)
if not call('pause').get('ok'): fail('no pause: PSX_X_DEBUG_PAUSE=1 is missing')

def step(n):
    while n > 0:
        k = min(n, 200); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def small(p):
    """the engine writes its PNGs uncompressed (4 MB at 4x): the same picture, deflated"""
    d = open(p, 'rb').read(); i = 8; chunks = []
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); chunks.append((k, d[i + 8:i + 8 + n])); i += 12 + n
    z = zlib.compress(zlib.decompress(b''.join(c for k, c in chunks if k == b'IDAT')), 1)
    out = [d[:8]]
    for k, c in [(k, c) for k, c in chunks if k not in (b'IDAT', b'IEND')] + [(b'IDAT', z), (b'IEND', b'')]:
        out.append(struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c)))
    open(p, 'wb').write(b''.join(out))

runs = []                                                              # [keys, VBlanks]
at = 0
def do(keys, n):
    global at
    put(1, keys)
    for _ in range(min(n, NEED - at)):
        step(1); at += 1
        if at % 2: continue
        p = f'{FRAMES}/f{at // 2 - 1:04d}.png'
        if not call('screenshot_hires', path=p).get('ok'): fail('no picture')
        small(p)
    if runs and runs[-1][0] == keys: runs[-1][1] += n
    else: runs.append([keys, n])
def total(): return at

hd0 = call('hd_textures').get('applied_draws', 0); first_sample = tap()
do('', 90)
i, way, still, old, shots, moves = 1, 1, 0, None, 0, collections.deque([(420, 'guns'), (520, 'fire'), (760, 'jump'), (1000, 'fire'), (1200, 'jump'), (1500, 'away'), (1620, 'roll')])
while total() < NEED:
    if moves and total() >= moves[0][0]:
        m = moves.popleft()[1]
        if m in ('guns', 'away'): do('TRIANGLE', 8); do('', 20)
        elif m == 'fire': do('CROSS', 90)
        elif m == 'jump': do('UP', 20); do('UP+SQUARE', 40); do('UP', 20)
        elif m == 'roll': do('CIRCLE', 8); do('', 50)
        continue
    x, y, z = pos()
    while 0 <= i < len(path) and math.hypot(path[i][0] - x, path[i][2] - z) < 900: i += way
    if not 0 <= i < len(path): way = -way; i += 2 * way                 # back the way she came
    tx, _, tz = path[i]
    err = (int(math.atan2(tx - x, tz - z) * 32768 / math.pi) - heading() + 32768) % 65536 - 32768
    turn = 'RIGHT' if err > 1500 else 'LEFT' if err < -1500 else ''
    do((turn if abs(err) > 9000 else '+'.join(filter(None, ['UP', turn]))) or 'UP', 4)
    still = still + 1 if old and math.hypot(x - old[0], z - old[2]) < 16 and abs(err) <= 9000 else 0; old = (x, y, z)
    if still >= 10: do('UP+SQUARE', 30); do('UP', 20); still = 0        # against a step: jump
end = pos(); put(1); samples = tap() - first_sample; hd = call('hd_textures').get('applied_draws', 0) - hd0
say('scene:', at, 'VBlanks, end', end, 'waypoint', i, 'of', len(path), 'HD draws', hd, 'samples', samples)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(first_sample), count=str(samples))
if not r.get('ok'): fail(f'no sound: {r}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for keys, n in runs: f.write(f'{n} {keys or "-"}\n')
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Tomb Raider (USA, SLUS-00152), build of this project on macOS, take "{os.path.basename(OUT)}": the start of the Caves
pictures: frames/f0000.png to f{SHOTS - 1:04d}.png, {SHOTS}, every picture of the game, 29.97 a second (one for two VBlanks), internal resolution {os.environ.get('IR', 'native')}, HD textures {'on, ' + str(hd) + ' draws replaced during the take' if hd else 'off'}
sound: sound.wav, 44100 Hz stereo, {samples} samples, of the same play
how it was played: by a script, not a person, from New Game
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
if not hd: fail('the HD pack replaced nothing during the take')
if sum(1 for _ in os.listdir(FRAMES)) < SHOTS: fail('pictures are missing')
print('FILM OK')
