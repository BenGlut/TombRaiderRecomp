"""xxh3.py: XXH3 64 bits, seed 0, in plain Python: the hash by which the engine names a texture. xxh3(bytes) -> int.

Written after xxHash (Copyright (C) 2012-2023 Yann Collet, BSD 2-Clause License, https://github.com/Cyan4973/xxHash), whose default secret
it uses. tools/assets/test_xxh3.py compares it with the engine's C copy."""
import struct
M = (1 << 64) - 1
P32_1, P32_2, P32_3 = 0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D
P1, P2, P3, P4, P5 = 0x9E3779B185EBCA87, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0x85EBCA77C2B2AE63, 0x27D4EB2F165667C5
MX1, MX2 = 0x165667919E3779F9, 0x9FB21C651E98DF25
SECRET = bytes.fromhex(
    'b8fe6c3923a44bbe7c01812cf721ad1cded46de9839097db7240a4a4b7b3671fcb79e64eccc0e578825ad07dccff7221'
    'b8084674f743248ee03590e6813a264c3c2852bb91c300cb88d0658b1b532ea371644897a20df94e3819ef46a9deacd8'
    'a8fa763fe39c343ff9dcbbc7c70b4f1d8a51e04bcdb45931c89f7ec9d9787364eac5ac8334d3ebc3c581a0fffa1363eb'
    '170ddd51b7f0da49d316552629d4689e2b16be587d47a1fc8ff8b8d17ad031ce45cb3a8f95160428afd7fbcabb4b407e')
r32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
r64 = lambda b, o: struct.unpack_from('<Q', b, o)[0]
rot = lambda v, n: (v << n | v >> 64 - n) & M
def fold(a, b): p = a * b; return (p & M) ^ (p >> 64)
def end3(h): h ^= h >> 37; h = h * MX1 & M; return h ^ h >> 32
def end64(h): h ^= h >> 33; h = h * P2 & M; h ^= h >> 29; h = h * P3 & M; return h ^ h >> 32
def mix(b, o, s): return fold(r64(b, o) ^ r64(SECRET, s), r64(b, o + 8) ^ r64(SECRET, s + 8))
K = struct.unpack('<8Q', SECRET[128:192]); LAST = struct.unpack('<8Q', SECRET[121:185]); MERGE = struct.unpack('<8Q', SECRET[11:75])
STRIPE = [struct.unpack('<8Q', SECRET[8 * i:8 * i + 64]) for i in range(16)]

def stripe(a, d, k):
    for i in range(8):
        v = d[i]; x = v ^ k[i]
        a[i ^ 1] += v; a[i] += (x & 0xFFFFFFFF) * (x >> 32)

def xxh3(b):
    n = len(b)
    if n <= 16:
        if n > 8:
            lo = r64(b, 0) ^ r64(SECRET, 24) ^ r64(SECRET, 32); hi = r64(b, n - 8) ^ r64(SECRET, 40) ^ r64(SECRET, 48)
            return end3((n + int.from_bytes(lo.to_bytes(8, 'little'), 'big') + hi + fold(lo, hi)) & M)
        if n >= 4:
            h = (r32(b, n - 4) + (r32(b, 0) << 32)) ^ r64(SECRET, 8) ^ r64(SECRET, 16)
            h ^= rot(h, 49) ^ rot(h, 24); h = h * MX2 & M; h ^= (h >> 35) + n; h = h * MX2 & M; return h ^ h >> 28
        if n: return end64((b[0] << 16 | b[n >> 1] << 24 | b[n - 1] | n << 8) ^ r32(SECRET, 0) ^ r32(SECRET, 4))
        return end64(r64(SECRET, 56) ^ r64(SECRET, 64))
    if n <= 128:
        h = n * P1
        for i in range((n - 1) // 32, -1, -1): h += mix(b, 16 * i, 32 * i) + mix(b, n - 16 * (i + 1), 32 * i + 16)
        return end3(h & M)
    if n <= 240:
        h = end3((n * P1 + sum(mix(b, 16 * i, 16 * i) for i in range(8))) & M)
        tail = mix(b, n - 16, 136 - 17) + sum(mix(b, 16 * i, 16 * (i - 8) + 3) for i in range(8, n // 16))
        return end3((h + tail) & M)
    a = [P32_3, P1, P2, P3, P4, P32_2, P5, P32_1]
    blocks = (n - 1) // 1024
    for at in range(blocks):
        for i in range(16): stripe(a, struct.unpack_from('<8Q', b, at * 1024 + i * 64), STRIPE[i])
        a = [((v & M) ^ (v & M) >> 47 ^ k) * P32_1 & M for v, k in zip(a, K)]
    for i in range((n - 1 - blocks * 1024) // 64): stripe(a, struct.unpack_from('<8Q', b, blocks * 1024 + i * 64), STRIPE[i])
    stripe(a, struct.unpack_from('<8Q', b, n - 64), LAST)
    a = [v & M for v in a]
    return end3((n * P1 + sum(fold(a[2 * i] ^ MERGE[2 * i], a[2 * i + 1] ^ MERGE[2 * i + 1]) for i in range(4))) & M)
