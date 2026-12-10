"""Saca archivos concretos (p. ej. sounds.xml) de los .a con modo 1 (LZW) y 2 (MiniZ).

Basado en la documentación del formato de Gibbed.Rebirth (Rick, licencia zlib).
Uso: python leer_xml.py <archivo.a> <ruta_interna> <salida> [msb|lsb]
"""
import struct
import sys
import zlib

from desempaquetar import name_hash, M32

M64 = (1 << 64) - 1


class Isaac:
    def __init__(self, seed):
        self.r = list(seed) + [0] * (256 - len(seed))
        self.m = [0] * 256
        self.a = self.b = self.c = 0
        self.i = 0
        self._init()

    @staticmethod
    def _mix(v):
        a, b, c, d, e, f, g, h = v
        a = (a ^ (b << 11)) & M32; d = (d + a) & M32; b = (b + c) & M32
        b = (b ^ (c >> 2)) & M32; e = (e + b) & M32; c = (c + d) & M32
        c = (c ^ (d << 8)) & M32; f = (f + c) & M32; d = (d + e) & M32
        d = (d ^ (e >> 16)) & M32; g = (g + d) & M32; e = (e + f) & M32
        e = (e ^ (f << 10)) & M32; h = (h + e) & M32; f = (f + g) & M32
        f = (f ^ (g >> 4)) & M32; a = (a + f) & M32; g = (g + h) & M32
        g = (g ^ (h << 8)) & M32; b = (b + g) & M32; h = (h + a) & M32
        h = (h ^ (a >> 9)) & M32; c = (c + h) & M32; a = (a + b) & M32
        return [a, b, c, d, e, f, g, h]

    def _init(self):
        v = [0x9E3779B9] * 8
        for _ in range(4):
            v = self._mix(v)
        for src in (self.r, self.m):
            for i in range(0, 256, 8):
                v = [(v[k] + src[i + k]) & M32 for k in range(8)]
                v = self._mix(v)
                self.m[i:i + 8] = v
        self._gen()

    def _gen(self):
        m, r = self.m, self.r
        self.c = (self.c + 1) & M32
        self.b = (self.b + self.c) & M32
        a, b = self.a, self.b
        for i in range(256):
            x = m[i]
            s = i & 3
            if s == 0:
                a ^= (a << 13) & M32
            elif s == 1:
                a ^= a >> 6
            elif s == 2:
                a ^= (a << 2) & M32
            else:
                a ^= a >> 16
            a = (a + m[(i + 128) & 255]) & M32
            m[i] = y = (m[(x & 0x3FC) >> 2] + a + b) & M32
            r[i] = b = (m[((y >> 8) & 0x3FC) >> 2] + x) & M32
        self.a, self.b = a, b

    def value(self):
        v = self.r[self.i]
        self.i += 1
        if self.i >= 256:
            self._gen()
            self.i = 0
        return v


def isaac_para(hb):
    seed = hb
    seed = ((seed << 32) | ((seed ^ (((seed ^ (seed << 15)) << 8) & M64) ^ (seed >> 9)) & M32)) & M64
    data = []
    for _ in range(256):
        part = ((seed >> 27) ^ (seed >> 45)) & M32
        shift = seed >> 59
        data.append(((part >> shift) | (part << ((-shift) & 31))) & M32)
        seed = (seed * 6364136223846793005 + 127) & M64
    return Isaac(data)


def miniz(data, off, length, hb):
    out = bytearray()
    pos = off
    comprimido = True
    isaac = None
    while True:
        flags = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        blen = flags & 0x7FFFFFFF
        ultimo = bool(flags & 0x80000000)
        bloque = bytearray(data[pos:pos + blen])
        pos += blen
        if not comprimido or (not ultimo and blen == 1024):
            comprimido = False
            isaac = isaac or isaac_para(hb)
            s = 0
            for o in range(blen):
                s = isaac.value() if o & 3 == 0 else s >> 8
                bloque[o] ^= s & 0xFF
            out += bloque
        else:
            d = zlib.decompressobj(-15)
            out += d.decompress(bytes(bloque), min(length - len(out), 1024))
        if ultimo:
            return bytes(out[:length])


def lzw(data, off, length, orden):
    out = bytearray()
    pos = off
    while len(out) < length:
        blen = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        bits = data[pos:pos + blen]
        pos += blen
        total = blen * 8
        bp = 0

        def leer(n):
            nonlocal bp
            v = 0
            for k in range(n):
                byte = bits[(bp + k) >> 3]
                if orden == "lsb":
                    v |= ((byte >> ((bp + k) & 7)) & 1) << k
                else:
                    v = (v << 1) | ((byte >> (7 - ((bp + k) & 7))) & 1)
            bp += n
            return v

        items = [(-1, i) for i in range(256)]
        clen = 8

        def dec(idx):
            s = bytearray()
            while idx != -1:
                prev, val = items[idx]
                s.append(val)
                idx = prev
            s.reverse()
            return bytes(s)

        prev = leer(clen)
        line = dec(prev)
        out += line
        last = line[0]
        while bp + clen <= total and len(out) < length:
            if len(items) + 1 >= 4096:
                items = [(-1, i) for i in range(256)]
                clen = 8
                prev = leer(clen)
                line = dec(prev)
                out += line
                last = line[0]
                continue
            while len(items) >= (1 << clen):
                clen += 1
            if bp + clen > total:
                break
            idx = leer(clen)
            if idx == len(items):
                items.append((prev, last))
                line = dec(idx)
            else:
                line = dec(idx)
                last = line[0]
                items.append((prev, last))
            last = line[0]
            out += line
            prev = idx
    return bytes(out[:length])


def main():
    archivo, interna, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    orden = sys.argv[4] if len(sys.argv) > 4 else "msb"
    data = open(archivo, "rb").read()
    modo = data[7]
    toff, n = struct.unpack_from("<IH", data, 8)
    objetivo = name_hash(interna)
    for i in range(n):
        ha, hb, off, length, _ = struct.unpack_from("<5I", data, toff + i * 20)
        if (ha | (hb << 32)) == objetivo:
            res = miniz(data, off, length, hb) if modo == 2 else lzw(data, off, length, orden)
            open(salida, "wb").write(res)
            print(f"ok {interna} modo={modo} {len(res)} bytes")
            return
    print(f"no esta {interna} en {archivo}")


if __name__ == "__main__":
    main()
