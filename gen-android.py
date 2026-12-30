#!/usr/bin/env python3
# Writes the project of each Android game from android/ and GAMES below.
#   gen-android.py [NAME ...]
import os, re, shutil, sys, textwrap, importlib.util
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
spec = importlib.util.spec_from_file_location("w", f"{here}/gen-wine.py"); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
share = "/mnt/shared/Scott Cowthon/"
TAP = "The game is made for touching: click where you would put your finger."
# apk, name, title, year, folder, package, version, comment, about, controls, size
def A(apk, name, title, year, folder, package, version, comment, about, controls=TAP, size="1200x720", engines=None, leftout=""):
    return dict(apk=apk + ".apk", ipa=apk + ".ipa" if engines else None, engines=engines, leftout=leftout, name=name, title=title, year=year, folder=folder, package="com.scottgames." + package, version=version, comment=comment, about=about, controls=controls, size=size)
from games_android import games, iphone
GAMES = games(A, TAP) + iphone(A, TAP)

def convert(g):
    W, H = map(int, g["size"].split("x"))
    return "python3 ipa2apk.py " + ("--portrait " if H > W else "") + f'"{g["ipa"]}" "{g["apk"]}"' + "".join(f' \\\n  "{e}.apk"' for e in g["engines"])

def make(g):
    name, title = g["name"], g["title"]
    var = re.sub(r"[^A-Z0-9]", "", name.upper())
    W, H = map(int, g["size"].split("x"))
    v = dict(NAME=name, TITLE=title, QTITLE=w.q(title), NIXTITLE=w.nixq(title), METATITLE=title.replace('"', ""), YEAR=str(g["year"]), VAR=var, FOLDER=g["folder"],
             APK=g["apk"], QAPK=w.q(g["apk"]), APKSHA="" if g["ipa"] else w.sha(share + g["apk"]), PACKAGE=g["package"], VERSION=g["version"], SIZE=g["size"],
             WINDOW=f"{W*3//4}x{H*3//4}", SMALL=f"{W*3//4}x{H*3//4}", COMMENT=g["comment"], NIXCOMMENT=w.nixq(g["comment"]), ABOUT=g["about"], CONTROLS=g["controls"],
             KIND="iPhone" if g["ipa"] else "Android", IPA=g["ipa"] or "", QIPA=w.q(g["ipa"] or ""), IPASHA=w.sha(share + g["ipa"]) if g["ipa"] else "",
             ZIPMORE=f' "{g["ipa"]}"' if g["ipa"] else "", INTROMORE="", LEFTOUT=g["leftout"], CONVERT=convert(g) if g["ipa"] else "",
             UNCHANGED="The game was made for the iPhone, and is converted for this." if g["ipa"] else "The game is not changed.",
             QZIPTITLE=w.q(title.replace(":", "")), QZIPUSAGE="'Usage: ./make-zip " + w.q(g["apk"]).replace("'", "'\\''") + (" " + w.q(g["ipa"]).replace("'", "'\\''") if g["ipa"] else "") + " [FOLDER]'")
    out = os.path.expanduser("~/Projects/") + name
    os.makedirs(out + "/nix", exist_ok=True); os.makedirs(out + "/.github/workflows", exist_ok=True); os.makedirs(out + "/android", exist_ok=True)
    T = lambda n: w.fill(open(f"{here}/android/{n}").read(), {"iphone"} if g["ipa"] else {"android"}, v)
    def put(path, text, mode=0o644):
        open(f"{out}/{path}", "w").write(text); os.chmod(f"{out}/{path}", mode)
    put(name, T("launcher"), 0o755); put("make-zip", T("make-zip"), 0o755)
    for n in ("package.nix", "flake.nix", "flake.lock", "LICENSE"): put(n, T(n))
    put("nix/module.nix", T("module.nix")); put(".gitignore", T("gitignore")); put(".github/workflows/build.yml", T("build.yml"))
    put("README.md", "\n\n".join(p if re.match(r"[-|`#<]|```", p) or "```" in p or "\n- " in p or "\n|" in p or "·" in p else textwrap.fill(p, 100, break_long_words=False, break_on_hyphens=False) for p in T("README.md").rstrip("\n").split("\n\n")) + "\n")
    for f in os.listdir(f"{here}/android/android"): shutil.copy(f"{here}/android/android/{f}", out + "/android/")
    if g["ipa"]: shutil.copy(f"{here}/ipa2apk.py", out + "/")
    shutil.copy(f"{here}/icons/{name}.png", out + "/icon.png")
    print(name)

if __name__ == "__main__":
    for g in GAMES:
        if not sys.argv[1:] or g["name"] in sys.argv[1:]: make(g)
