#!/usr/bin/env python3
"""title.py: from the title screen, the passport's Load Game brings the save of the card back (caves.py save made it). Judge the pictures too."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
def pos(): return struct.unpack('<iii', ram(0x80176844, 12))
def there(): p = pos(); return p[:2] == (8704, 3840) and abs(p[2] - 67851) < 64
call('turbo', enabled=1); frames(1800)
for _ in range(4): press('CROSS', hold=6, after=20); frames(180)          # the films
frames(1500); shot('ring')
if there(): fail('she is already at the saved spot: this proves nothing')
press('CROSS', hold=8, after=60); frames(1000); shot('ring-up')       # the last film or fade: the ring turns from here
for k, key in enumerate(('CROSS', 'LEFT', 'CROSS', 'CROSS', 'CROSS', 'CROSS'), 1):
    press(key, hold=8, after=60); frames(400); shot(f'k{k}-{key}')
    if there(): break
if not there(): fail(f'the save did not come back from the title: Lara at {pos()}')
call('turbo', enabled=0); frames(300); shot('loaded'); say('loaded from the title menu: Lara is at', pos())
report(); print('ROUTE OK')
