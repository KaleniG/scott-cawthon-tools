#!/usr/bin/env python3
"""fades.py GAME.exe: how to repair a mistake in the engine of Multimedia Fusion 2, as changes of the file.

When an object has faded in, the engine removes the picture of the fade, but only a moment later, and
that picture then still asks for its object. If the game deletes the object in between, which
happens when a fade is already over in the first moment of a page, its memory is gone by then, and
the game crashes, sometimes. So the change lets the picture finish with its object at once, and
gives it an empty object for later: unused memory after the engine's own, which is always zero."""
import struct, sys


def changes(file):
    """[(place in the file, bytes there now, bytes that it gets)], the one that uses the others last"""
    with open(file, "rb") as f:
        d = f.read(0x200000)
    pe = struct.unpack_from("<I", d, 60)[0]
    count, optional = struct.unpack_from("<H", d, pe + 6)[0], struct.unpack_from("<H", d, pe + 20)[0]
    parts = {}
    for n in range(count):
        name, size, at, length, place = struct.unpack_from("<8sIIII", d, pe + 24 + optional + 40 * n)
        parts[name.rstrip(b"\0").decode()] = (size, at, length, place)
    size, at, length, place = parts[".text"]
    code = d[place:place + length]

    def find(text):
        found = code.find(bytes.fromhex(text))
        if found < 0 or code.find(bytes.fromhex(text), found + 1) >= 0:
            raise SystemExit(f"{file}: the engine looks different than expected")
        return found

    # mov eax, [esi+0xd4] (the picture); or [eax+0x14], 4; mov [esi+0xd4], 0
    old = "8b86d400000083481404"
    here = find(old + "c786d400000000000000")
    # the function that finishes a fade-in: push esi; mov esi, [ecx+0xb4]; ...; mov edi, [esi+0x128]
    finish = find("568bb1b400000085f6742b578bbe28010000")
    room = size + 15 & ~15  # unused, after the last function
    used, start, _, _ = parts[".data"]
    empty = start + used + 15 & ~15
    if empty + 0x140 > (start + used + 4095 & ~4095):
        raise SystemExit(f"{file}: no room for an empty object")
    new = bytes.fromhex(old + "50 8bc8 ba03000000")  # keep eax; ecx: the picture; edx: 3, it goes
    new += b"\xe8" + struct.pack("<i", finish - (room + len(new) + 5))
    new += bytes.fromhex("58 e800000000")  # eax back; call the next line, to know where this is
    after = at + room + len(new)
    new += bytes.fromhex("59 81c1") + struct.pack("<i", empty - after)  # pop ecx; add ecx, ...
    new += bytes.fromhex("8988b4000000 c3")  # mov [eax+0xb4], ecx; ret
    if room + len(new) > length or any(code[room:room + len(new)]):
        raise SystemExit(f"{file}: no room for the change")
    call = b"\xe8" + struct.pack("<i", room - (here + 5)) + b"\x90" * 5
    return [(place + room, bytes(len(new)), new), (place + here, bytes.fromhex(old), call)]


if __name__ == "__main__":
    for place, old, new in changes(sys.argv[1]):
        print(place, old.hex(), new.hex())
