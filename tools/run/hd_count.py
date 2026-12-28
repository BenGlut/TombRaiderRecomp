#!/usr/bin/env python3
"""hd_count.py: New Game to the Caves with the HD mod on; how many texture draws the pack replaced over 30 s (rule C29: applied_draws)."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
def seen(): h = call('hd_textures'); return {k: v for k, v in h.items() if k not in ('id', 'ok') and isinstance(v, (bool, int, str))}
call('turbo', enabled=1); frames(1800)
reach('caves', lambda: struct.unpack('<iii', ram(0x80176844, 12)) == (75264, 3072, 3584), keys='CROSS', limit=300, every=60, patience=300)
call('turbo', enabled=0); frames(600)
a = seen(); frames(1800); b = seen(); shot('caves-hd')
say('HD now', b)
q = b.get('draw_queries', 0) - a.get('draw_queries', 0); n = b.get('applied_draws', 0) - a.get('applied_draws', 0)
say(f'over 1800 VBlanks: {n} of {q} texture draws replaced ({100 * n / max(q, 1):.1f} %)')
print('dump on', call('hd_textures', dump=1).get('ok'))       # the names the game asks for, to compare with the pack's (hd.sh)
frames(1800); h = seen(); say('dumping', {k: h.get(k) for k in ('dumped_textures', 'pending_dump_sources')}); call('hd_textures', dump=0); frames(600)
open(f'{W}/logs/hd-ram.bin', 'wb').write(ram(0x80000000, 0x200000))      # game data, ignored: for tools/study/prims.py
report()
if not n: fail('the HD pack replaced nothing')
print('ROUTE OK')
