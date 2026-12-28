#!/usr/bin/env python3
"""hd_scenes.py: the draws replaced by HD pictures, scene by scene, for docs/hd-coverage.json (rule C29). Run it with the mod on:
tools/run/hd_scenes.sh. The counters are the engine's (applied_draws, draw_queries); each scene is the difference between its two ends."""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
def counts(): h = call('hd_textures'); return h.get('applied_draws', 0), h.get('draw_queries', 0)
scenes = {}; last = counts()
def scene(name, picture=True):
    global last
    now = counts(); scenes[name] = [now[0] - last[0], now[1] - last[1]]; last = now
    say(name, scenes[name])
    if picture: shot(name.replace(' ', '-').replace(',', ''))
call('turbo', enabled=1); frames(1800)
for _ in range(4): press('CROSS', hold=6, after=20); frames(180)          # the films
frames(1500); scene('start and films')
call('turbo', enabled=0)
press('CROSS', hold=8, after=60); frames(900); scene('title, ring and passport')
press('CIRCLE', hold=8, after=60); frames(300); last = counts()
call('turbo', enabled=1)
reach('caves', lambda: struct.unpack('<iii', ram(0x80176844, 12)) == (75264, 3072, 3584), keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(300); last = counts()
frames(1800); scene('Caves, standing at the start')
press('SELECT', hold=8, after=60); frames(600); scene('Caves, inventory'); press('SELECT', hold=8, after=60); frames(120); last = counts()
for keys, n in (('UP', 90), ('UP+RIGHT', 30), ('UP', 120), ('TRIANGLE', 8), ('', 40), ('CROSS', 180), ('UP+SQUARE', 40), ('UP', 120), ('UP+LEFT', 30), ('UP', 180), ('', 120)):
    put(1, keys); frames(n)
put(1); scene('Caves, running and firing')
json.dump(scenes, open(f'{W}/logs/hd-scenes.json', 'w'), indent=1); report(); print('ROUTE OK')
