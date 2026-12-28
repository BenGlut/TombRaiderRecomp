#!/usr/bin/env python3
"""caves.py save|load: New Game to the Caves, then
  save: Lara is moved next to the level's save crystal (memory write, a shortcut of the test) and saves with the player's own buttons;
  load: from a new start, the passport's Load Game brings her back to that spot.
Both say what the CD drive and the three sound taps did over 30 s of play. Addresses: USA Rev 6 (SLUS-00152), Lara's item in the Caves.
Start the pair with no save on the test card: tools/run/caves.sh"""
import json, os, struct, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

LARA = 0x80176844                                       # x, y, z of Lara's item; its room number is 24 bytes before, its heading 14 after
START, SPOT = (75264, 3072, 3584), (8704, 3840, 67851)  # where the level puts her; just before the crystal of room 20 (z 68096)
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def there(): p = pos(); return p[:2] == SPOT[:2] and abs(p[2] - SPOT[2]) < 64    # she settles a few units off each time
def saved():
    cards = os.environ['CARD'].split(':') if os.environ.get('CARD') else glob.glob(f'{W}/saves-test/card*.mcd')   # CARD: a kit's own cards
    return any(os.path.isfile(f) and b'BASLUS-00152TOMBRAID' in open(f, 'rb').read() for f in cards)
def sound(label, n=1800):
    """30 s of play: what the CD drive says, and how much each tap heard."""
    a = call('audio_stats'); frames(n); b = call('audio_stats'); cd = call('cdrom_state')
    heard = {x['name']: y['audible'] - x['audible'] for x, y in zip(a['taps'], b['taps'])}
    came = {x['name']: y['frames'] - x['frames'] for x, y in zip(a['taps'], b['taps'])}
    say(label, f'over {n} VBlanks: frames {came}, audible {heard}, underruns {b.get("out", {}).get("underruns")}')
    say(label, 'cd', json.dumps({k: v for k, v in cd.items() if k not in ('id', 'ok') and not isinstance(v, (list, dict))})[:600])
    shot(label)
def poke(address, data):
    for i, v in enumerate(data): call('write_ram', addr=hex(address + i), val=hex(v))

mode = sys.argv[1]
if mode == 'save' and saved(): fail('the test card already holds a save: set saves-test aside first')
if mode == 'load' and not saved(): fail('no save on the test card: run caves.py save first')
call('turbo', enabled=1)
frames(1800)
reach('caves', lambda: pos() == START, keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0)
frames(600)
if mode == 'save':
    sound('new-game')
    x, y, z = SPOT
    for _ in range(4): poke(LARA, struct.pack('<iii', x, y, z)); poke(LARA - 24, struct.pack('<h', 20)); poke(LARA + 14, b'\0\0')
    frames(240); shot('at-crystal')
    press('CROSS', hold=20, after=240); shot('dialog')       # "Save game" / "Exit without saving"
    press('CROSS', hold=20, after=600); shot('after-save')
    if not saved(): fail('nothing was saved on the card')
    say('saved: BASLUS-00152TOMBRAID is on the card, Lara at', pos())
    sound('after-save')
else:
    press('SELECT', hold=8, after=200); press('DOWN', hold=8, after=200); press('CROSS', hold=8, after=240); shot('passport')   # "Restart Level"
    press('LEFT', hold=8, after=150); shot('load-page')
    press('CROSS', hold=8, after=300); shot('card')
    press('CROSS', hold=8, after=300); shot('list')
    for _ in range(3):
        if there(): break
        press('CROSS', hold=8, after=600)
    frames(900)
    if not there(): fail(f'the save did not bring Lara back: she is at {pos()}')
    say('loaded: Lara is at', pos())
    sound('loaded')                                        # the spot has no music trigger and Lara stands still: silence here
    a = call('audio_stats'); press('TRIANGLE', hold=8, after=60); press('CROSS', hold=180, after=60); b = call('audio_stats')
    heard = {x['name']: y['audible'] - x['audible'] for x, y in zip(a['taps'], b['taps'])}
    say('guns drawn and fired after the load: audible', heard); shot('guns')
    if not heard['spu_out']: fail('no sound after the load: the pistols were silent')
report()
print('ROUTE OK')
