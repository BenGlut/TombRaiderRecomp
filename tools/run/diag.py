#!/usr/bin/env python3
"""diag.py [seconds]: the route of level1.py for [seconds], then where the program is: registers over time, GPU, CD, interrupts, decoder."""
import json, os, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 100
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
t0 = time.time()
while time.time() - t0 < LIMIT:
    if time.time() - t0 > 30: call('set_input', port=1, buttons='0xbfff'); frames(6); call('clear_input')
    frames(230)
def show(cmd, n=700, **kw): print(cmd, json.dumps(call(cmd, **kw))[:n], flush=True)
for c in ('gpu_state', 'cdrom_state', 'irq_state', 'mdec_state'): show(c)
seen = collections.Counter(); ra = collections.Counter(); first = None
for _ in range(60):
    r = call('get_registers'); first = first or r; seen[r.get('pc', r.get('cop0_epc'))] += 1; ra[r['gpr'][31] if isinstance(r.get('gpr'), list) else None] += 1; time.sleep(0.05)
print('registers', json.dumps(first)[:900]); print('pc/epc', seen.most_common(10)); print('ra', ra.most_common(10))
show('read_ram', 200, addr='0x80000080', len=32)
show('dispatch_tail', 900); show('overlay_loader_status', 500)
call('screenshot_file', path=f'{W}/logs/shots/diag.png')
ram = bytearray()
for a in range(0, 0x200000, 0x8000): ram += bytes.fromhex(call('read_ram', addr=hex(0x80000000 + a), len=0x8000).get('hex', ''))
open(f'{W}/logs/ram.bin', 'wb').write(ram); print('ram bytes', len(ram))
