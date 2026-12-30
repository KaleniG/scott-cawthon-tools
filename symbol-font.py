# symbol-font.py SOURCE.ttf NAME OUT.ttf : a copy of a font under another name, marked as a
# "symbol" font, for old games that ask for a font which doesn't exist here and with that mark.
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
src, name, out = sys.argv[1:]
f = TTFont(src)
best = f.getBestCmap()
t = CmapSubtable.newSubtable(4); t.platformID = 3; t.platEncID = 0; t.language = 0
t.cmap = {}
for b in range(0x20, 0x100):
    try: u = ord(bytes([b]).decode("cp1252"))
    except UnicodeDecodeError: continue
    if u in best: t.cmap[0xF000 + b] = best[u]
f["cmap"].tables = [t]
f["OS/2"].ulCodePageRange1 = 1 << 31; f["OS/2"].ulCodePageRange2 = 0
f["OS/2"].usFirstCharIndex = 0xF020; f["OS/2"].usLastCharIndex = 0xF0FF
keep = {0: f["name"].getDebugName(0), 13: f["name"].getDebugName(13), 14: f["name"].getDebugName(14)}
f["name"].names = []
for i, s in {1: name, 2: "Regular", 3: name, 4: name, 6: name, **keep}.items():
    if s: f["name"].setName(s, i, 3, 0 if False else 1, 0x409)
for tag in ("GSUB", "GPOS", "GDEF", "kern", "DSIG"):
    if tag in f: del f[tag]
f.save(out)
