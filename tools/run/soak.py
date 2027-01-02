#!/usr/bin/env python3
"""soak.py <minutes>: on the running game (after caves.py load), at the console's speed, the pad keeps playing on the spot: turn, draw, fire, jump,
open the inventory. Only real play counts (rule C98): every half minute Lara's life and place are read; dead, out of the level or in the same place
three times, the state saved at the start is loaded again and that half minute is not counted. Each minute: VBlanks a second, sound gaps, Lara's
place. At the end: the slowest minute, gaps, the minutes really played, deaths, the sound heard, unknown code, interpreter."""
import os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
LARA, LEVEL, CAVES = 0x80176844, 0x80087668, 1      # x, y, z of Lara's item (her life is 14 bytes before); the level's number (1 = the Caves)
def gaps(): return call('audio_stats').get('out', {}).get('underruns')
def heard(): return {t['name']: t['audible'] for t in call('audio_stats')['taps']}
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def life(): return struct.unpack('<h', ram(LARA - 14, 2))[0]
def state(op):
    r = call('savestate', op=op, slot=0); frames(180)
    say(f'state {op}: {"done" if r.get("ok") else r.get("error")}, life {life()}, Lara at {pos()}')
minutes = float(sys.argv[1]); call('turbo', enabled=0)
if not (0 < life() <= 1000 and u32(LEVEL) == CAVES): fail(f'the test does not start in play: life {life()}, level {u32(LEVEL)}')
state('save')
moves = [('LEFT', 30), ('', 120), ('TRIANGLE', 8), ('', 60), ('CROSS', 60), ('', 60), ('RIGHT', 30), ('', 60), ('SQUARE', 8), ('', 90), ('TRIANGLE', 8), ('', 120),
         ('SELECT', 8), ('', 180), ('SELECT', 8), ('', 180)]
start = time.time(); g0 = gaps(); a0 = heard(); first = frame(); t0 = start; f0 = first; rates = []; k = 0
half = start; places = [pos()]; played = 0.0; deaths = 0
def look():
    """the half minute that ends now: played only when Lara lives, is in the level and has moved"""
    global half, places, played, deaths
    now = time.time(); p, hp, level = pos(), life(), u32(LEVEL)
    still = places[-2:] == [p, p]
    if hp <= 0 or level != CAVES or still:
        deaths += hp <= 0
        say(f'not counted: life {hp}, level {level}, Lara at {p}'); put(1); state('load'); places = [pos()]
    else: played += now - half; places.append(p)
    half = time.time()
while time.time() - start < minutes * 60:
    keys, n = moves[k % len(moves)]; k += 1; put(1, keys); frames(n)
    if time.time() - half >= 30: look()
    if time.time() - t0 >= 60:
        t1, f1 = time.time(), frame(); rates.append((f1 - f0) / (t1 - t0)); t0, f0 = t1, f1
        say(f'minute {len(rates)}: {rates[-1]:.2f} VBlanks a second, sound gaps {gaps() - g0}, life {life()}, Lara at {pos()}')
        shot(f'minute-{len(rates):02d}')
put(1); look(); el = time.time() - start; a1 = heard(); total = frame() - first
was = call('hd_textures').get('applied_draws', 0); state('load'); frames(300)                          # the HD pack after a save state is loaded
a = call('hd_textures'); frames(600); b = call('hd_textures')
say(f"after a state load: {b.get('applied_draws', 0) - a.get('applied_draws', 0)} of {b.get('draw_queries', 0) - a.get('draw_queries', 0)} textured draws replaced")
say(f'soak: {el / 60:.1f} min, {total} VBlanks, {total / el:.2f} a second on average, slowest minute {min(rates or [0]):.2f}, sound gaps {gaps() - g0}')
say(f'played {min(played, el) / 60:.1f} of {el / 60:.1f} minutes, {deaths} deaths, sound heard {(a1["host"] - a0.get("host", 0)) / 44100:.0f} s')
print('audible samples during the soak:', {n: a1[n] - a0.get(n, 0) for n in a1})
report(); print('ROUTE OK')
