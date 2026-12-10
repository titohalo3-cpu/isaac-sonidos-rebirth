"""Desempaqueta un archivo .a de The Binding of Isaac: Rebirth (formato ARCH000).

Basado en la documentación del formato de Gibbed.Rebirth (Rick, licencia zlib).
Uso: python desempaquetar.py <archivo.a> <filelist.txt> <carpeta_salida> [nombres_extra.txt]
"""
import struct
import sys
from pathlib import Path

M32 = 0xFFFFFFFF


def hash_a(p):
    h = 5381
    for c in p:
        h = (h * 33 + (ord(c) & 0xFF)) & M32
    return h


def hash_b(p):
    h = 0x5BB2220E
    for c in p:
        h = ((h ^ ord(c)) * 0x1000193) & M32
    return h


def name_hash(p):
    p = p.lower()
    return hash_a(p) | (hash_b(p) << 32)


def bogocrypt1(buf, key):
    for i in range(0, len(buf), 4):
        buf[i] ^= key & 0xFF
        buf[i + 1] ^= (key >> 8) & 0xFF
        buf[i + 2] ^= (key >> 16) & 0xFF
        buf[i + 3] ^= (key >> 24) & 0xFF
        m = key & 15
        if m == 2:
            buf[i], buf[i + 3] = buf[i + 3], buf[i]
            buf[i + 1], buf[i + 2] = buf[i + 2], buf[i + 1]
        elif m == 9:
            buf[i], buf[i + 1] = buf[i + 1], buf[i]
            buf[i + 2], buf[i + 3] = buf[i + 3], buf[i + 2]
        elif m == 13:
            buf[i], buf[i + 2] = buf[i + 2], buf[i]
            buf[i + 1], buf[i + 3] = buf[i + 3], buf[i + 1]
        k8 = (key << 8) & M32
        t = (key ^ k8) >> 9
        key ^= (t ^ k8 ^ (((t ^ key ^ k8) << 23) & M32)) & M32
        key &= M32
    return key


def leer_entrada(data, off, length, hash_b_part):
    key = ((hash_b_part ^ 0xF9524287) | 1) & M32
    out = bytearray()
    pos, remaining = off, length
    while remaining > 0:
        blen = min(1024, (remaining + 3) & ~3)
        real = min(1024, remaining)
        block = bytearray(data[pos:pos + blen])
        block += b"\0" * (blen - len(block))
        key = bogocrypt1(block, key)
        out += block[:real]
        pos += blen
        remaining -= blen
    return bytes(out)


def main():
    archivo, filelist, salida = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    nombres = [l.strip() for l in open(filelist, encoding="utf-8", errors="ignore") if l.strip()]
    if len(sys.argv) > 4:
        nombres += [l.strip() for l in open(sys.argv[4], encoding="utf-8") if l.strip()]
    tabla = {}
    for n in nombres:
        for cand in (n, "resources/" + n):
            tabla.setdefault(name_hash(cand), n)

    data = open(archivo, "rb").read()
    assert data[:7] == b"ARCH000", "no es un archivo ARCH000"
    modo = data[7]
    tabla_off, cuenta = struct.unpack_from("<IH", data, 8)
    print(f"modo={modo} entradas={cuenta}")
    ok = desconocidos = 0
    for i in range(cuenta):
        ha, hb, off, length, _chk = struct.unpack_from("<5I", data, tabla_off + i * 20)
        h = ha | (hb << 32)
        nombre = tabla.get(h)
        if nombre is None:
            nombre = f"__UNKNOWN/{h:016X}.unknown"
            desconocidos += 1
        nombre = nombre.lstrip("/")
        if nombre.startswith("resources/"):
            nombre = nombre[len("resources/"):]
        destino = salida / nombre
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(leer_entrada(data, off, length, hb))
        ok += 1
    print(f"extraidos={ok} sin_nombre={desconocidos}")


if __name__ == "__main__":
    main()
