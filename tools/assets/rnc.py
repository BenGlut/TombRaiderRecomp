"""rnc.py: unpack a file packed with Rob Northen's compression, method 2 (the full-screen pictures of Tomb Raider, DELDATA/*.RAW).
The header holds the unpacked size and a checksum of the result, which is checked. Python 3, standard library only."""
import struct

def crc16(data):
    table = []
    for i in range(256):
        c = i
        for _ in range(8): c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
        table.append(c)
    c = 0
    for b in data: c = table[(c ^ b) & 255] ^ c >> 8
    return c

def unpack(data):
    """-> the unpacked bytes; ValueError when this is not such a file or the result does not match its checksum"""
    if data[:4] != b'RNC\x02': raise ValueError('not an RNC method 2 file')
    size, _, check = struct.unpack_from('>IIH', data, 4)
    out = bytearray(); at = 18; bits = 0; left = 0
    def byte():
        nonlocal at
        at += 1; return data[at - 1]
    def bit(n=1):
        nonlocal bits, left
        v = 0
        for _ in range(n):
            if not left: bits = byte(); left = 8
            left -= 1; v = v << 1 | bits >> left & 1
        return v
    def offset():
        high = 0
        if bit():
            high = bit()
            if bit():
                high = high << 1 | bit() | 4
                if not bit(): high = high << 1 | bit()
            elif not high: high = bit() + 2
        return (high << 8 | byte()) + 1
    def copy(count, back):
        if back > len(out): raise ValueError('RNC: a copy from before the start')
        for _ in range(count): out.append(out[-back])
    bit(2)                                                  # locked, keyed: neither is used on this disc
    try:
        while len(out) < size:
            if not bit(): out.append(byte())
            elif bit():
                if not bit(): copy(2, byte() + 1); continue
                count = 3
                if bit():
                    count = byte() + 8
                    if count == 8: bit(); continue          # the end of a block
                copy(count, offset())
            else:
                count = bit() + 4
                if bit(): count = (count - 1 << 1) + bit()
                if count != 9: copy(count, offset())
                else:
                    for _ in range((bit(4) << 2) + 12): out.append(byte())
    except IndexError: raise ValueError('RNC: the file ends too early')
    if len(out) != size or crc16(out) != check: raise ValueError('RNC: the result does not match the checksum')
    return bytes(out)
