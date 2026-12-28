#!/usr/bin/env python3
"""level1.py [seconds]: from power-on, press CROSS until the first level runs; a picture (video memory) every 4 s in logs/shots,
with the CD state and the sound figures. A first route: it presses blindly and proves nothing by itself; look at the pictures."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 240
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
def short(d, keys=None): return {k: v for k, v in d.items() if k not in ('id', 'ok') and (keys is None or k in keys) and not isinstance(v, (list, dict))}
t0 = time.time(); n = 0
while time.time() - t0 < LIMIT:
    if time.time() - t0 > 30:
        call('set_input', port=1, buttons='0xbfff'); frames(6); call('clear_input')      # CROSS, active low
    frames(230); n += 1
    call('screenshot_file', path=f'{W}/logs/shots/level-{n:03d}.png')
    cd = call('cdrom_state'); print(f'{n:3d} {time.time() - t0:6.1f}s cd stat={cd.get("stat")} mode={cd.get("mode")}', flush=True)
    if n % 6 == 0: print('    audio', json.dumps(short(call('audio_stats')))[:400], flush=True)
print('audio', json.dumps(call('audio_stats'))[:900])
print('cd commands', json.dumps(call('cdrom_command_history'))[:1200])
r = call('audio_wav', path=f'{W}/logs/level.wav'); print('audio_wav', json.dumps(r)[:300])
print('unknown dispatches', call('dispatch_stats'))
s = call('dirty_ram_stats'); print('interpreter', short(s)); print('interpreter top', json.dumps(sorted(s.get('per_pc', []), key=lambda e: -max([v for v in e.values() if isinstance(v, int)] or [0]))[:8])[:900])
