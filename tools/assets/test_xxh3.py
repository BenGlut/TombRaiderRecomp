#!/usr/bin/env python3
"""test_xxh3.py: xxh3.py against the engine's C copy of xxHash, on every length up to 2050 and on whole texture pages."""
import ctypes, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from xxh3 import xxh3
third = os.path.join(HERE, '..', '..', 'psxrecomp', 'runtime', 'third_party')
with tempfile.TemporaryDirectory() as tmp:
    c, so = os.path.join(tmp, 'x.c'), os.path.join(tmp, 'x.so')
    open(c, 'w').write('#define XXH_INLINE_ALL\n#include "xxhash.h"\nunsigned long long h(const void*p,int n){return XXH3_64bits(p,n);}\n')
    subprocess.run([os.environ.get('CC', 'cc'), '-O2', '-shared', '-fPIC', '-o', so, '-I', third, c], check=True)
    h = ctypes.CDLL(so).h; h.restype = ctypes.c_uint64; random.seed(1)
    lengths = list(range(2051)) + [4096, 65535, 65536, 65537] * 3
    bad = [n for n in lengths for b in [random.randbytes(n)] if xxh3(b) != h(b, n)]
print(f'xxh3: {len(lengths)} lengths, {len(bad)} differences', bad[:8]); sys.exit(bool(bad))
