#!/usr/bin/env python3
"""soak.py <minutes>: on the running game (after caves.py load), at the console's speed, the pad keeps playing on the spot: turn, draw, fire, jump,
open the inventory. Each minute: VBlanks a second, sound gaps, Lara's place. At the end: the slowest minute, gaps, unknown code, interpreter."""
import os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
def gaps(): return call('audio_stats').get('out', {}).get('underruns')
def heard(): return {t['name']: t['audible'] for t in call('audio_stats')['taps']}
minutes = float(sys.argv[1]); call('turbo', enabled=0)
moves = [('LEFT', 30), ('', 120), ('TRIANGLE', 8), ('', 60), ('CROSS', 60), ('', 60), ('RIGHT', 30), ('', 60), ('SQUARE', 8), ('', 90), ('TRIANGLE', 8), ('', 120),
         ('SELECT', 8), ('', 180), ('SELECT', 8), ('', 180)]
start = time.time(); g0 = gaps(); a0 = heard(); first = frame(); t0 = start; f0 = first; rates = []; k = 0
while time.time() - start < minutes * 60:
    keys, n = moves[k % len(moves)]; k += 1; put(1, keys); frames(n)
    if time.time() - t0 >= 60:
        t1, f1 = time.time(), frame(); rates.append((f1 - f0) / (t1 - t0)); t0, f0 = t1, f1
        say(f'minute {len(rates)}: {rates[-1]:.2f} VBlanks a second, sound gaps {gaps() - g0}, Lara at {struct.unpack("<iii", ram(0x80176844, 12))}')
        shot(f'minute-{len(rates):02d}')
put(1); el = time.time() - start; a1 = heard()
say(f'soak: {el / 60:.1f} min, {frame() - first} VBlanks, {(frame() - first) / el:.2f} a second on average, slowest minute {min(rates or [0]):.2f}, sound gaps {gaps() - g0}')
print('audible samples during the soak:', {n: a1[n] - a0.get(n, 0) for n in a1})
report(); print('ROUTE OK')
