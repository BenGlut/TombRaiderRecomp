#!/usr/bin/env python3
"""hd_shots.py hd|native: two views of the start of the Caves at the run's resolution (IR=4x), with the HD mod on or off (tools/run/hd_look.sh).
The pack cannot be switched during a game for this: the engine then forgets which textures the level has uploaded and replaces nothing."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
KIND = sys.argv[1]
def view(name):
    n = call('hd_textures').get('applied_draws', 0); frames(120); n = call('hd_textures').get('applied_draws', 0) - n
    if (n > 0) != (KIND == 'hd'): fail(f'{KIND}: {n} draws replaced over 120 VBlanks')
    r = call('screenshot_hires', path=f'{W}/logs/shots/{name}-{KIND}.png'); frames(30)
    say(name, KIND, n, 'draws replaced,', r.get('width'), 'x', r.get('height'))
call('turbo', enabled=1); frames(1800)
reach('caves', lambda: struct.unpack('<iii', ram(0x80176844, 12)) == (75264, 3072, 3584), keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(900); view('start')
press('UP', hold=45); frames(300); view('ahead')
report(); print('ROUTE OK')
