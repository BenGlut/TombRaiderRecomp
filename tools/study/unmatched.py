#!/usr/bin/env python3
"""unmatched.py <pack-names.txt> <dumps folder>...: why drawn textures have no HD picture. A name is texupload-P4-<page>-<palette>-...; each drawn
name is counted as: its page and palette are both in the pack (the rectangle may differ), the pack has the page with other palettes only, the pack
does not have the page."""
import os, re, sys
KEY = re.compile(r'texupload-\w+?-([0-9A-F]{16})(?:-([0-9A-F]{16}))?-')
def key(name): m = KEY.match(name); return m and (m[1], m[2])
pack = set(filter(None, map(key, open(sys.argv[1]).read().split()))); pages = {p for p, _ in pack}
for folder in sys.argv[2:]:
    seen = {}
    for name in os.listdir(folder):
        k = key(name)
        if k: seen.setdefault('page and palette' if k in pack else 'page only' if k[0] in pages else 'no page', []).append(name)
    print(folder)
    for kind, names in sorted(seen.items()):
        print(f'  {kind}: {len(names)} names, {len({key(n)[0] for n in names})} pages, e.g. {sorted(names)[:3]}')
