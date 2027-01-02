#!/usr/bin/env python3
# Writes the project of each Windows game from wine/ and games_wine.py.
#   gen-wine.py [NAME ...]      (all, without names)
# Makes ~/Projects/NAME; doesn't commit. icons/NAME.png must exist.
import base64, hashlib, json, os, re, shutil, sys, textwrap, fades
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from games_wine import GAMES
src = os.path.expanduser("~/.cache/scott/src/")
projects = os.path.expanduser("~/Projects/")
T = lambda n: open(f"{here}/wine/{n}").read()
DXVK = "d85ce7c79f57ecd765aaa1b9e7007cb875e6fde9f6d331df799bce73d513ce87"
sums_file = os.path.expanduser("~/.cache/scott/sums.json")
sums = json.load(open(sums_file)) if os.path.exists(sums_file) else {}

def sha(p):
    k = f"{p}:{os.path.getsize(p)}"
    if k not in sums:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            while b := f.read(1 << 20): h.update(b)
        sums[k] = h.hexdigest()
        json.dump(sums, open(sums_file, "w"))
    return sums[k]

def q(s):   # for bash
    return '"' + re.sub(r'([\\"$`])', r'\\\1', s) + '"'
def nixq(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("${", "\\${") + '"'

def fill(text, flags, v):
    out, stack = [], []
    # a flag can have a minus in it
    for line in text.split("\n"):
        if m := re.fullmatch(r"#\{([\w-]+)", line): stack.append(m[1] in flags); continue
        if line == "#}": stack.pop(); continue
        if all(stack): out.append(line)
    assert not stack
    text = "\n".join(out)
    for _ in range(2):
        text = re.sub(r"@([A-Z0-9]+)@", lambda m: v[m[1]], text)
    return re.sub(r"\n{3,}", "\n\n", text)

def wrap(s):
    out = []
    for p in s.split("\n\n"):
        out.append(p if re.match(r"[-|`#]", p) else textwrap.fill(p, 100, break_long_words=False, break_on_hyphens=False))
    return "\n\n".join(out)

def make(g):
    name, title = g["name"], g["title"]
    d = src + g["dir"]
    kind = g.get("kind", "copy")
    flags = {kind} | set(g.get("flags", []))
    if flags & {"left", "small-window", "plain-screen"}: flags.add("ownx")
    if flags & {"fullwin", "bars", "ownx"}: flags.add("xdo")
    if flags & {"left", "small-window"}: flags.add("moving")
    if "server" not in flags: flags.add("no-server")
    if "oldname" not in flags: flags.add("no-oldname")
    if "bars" not in flags: flags.add("no-bars")
    if (flags & {"bars", "left"} or flags >= {"fullwin", "window"} or flags >= {"small-window", "window"}) and "steady" not in flags: flags.add("cover") # steady: starts without flickering
    flags.add("built" if flags & {"bars", "cover", "window"} else "no-built")
    if "window" not in flags: flags.add("no-window")
    if flags & {"follow", "window"}: flags.add("free-mouse")
    if "follow" not in flags: flags.add("no-follow")
    assert not flags >= {"follow", "gather"}
    helpfolder = "draw" if "gather" in flags else "mouse" # what start.exe loads into the game
    flags.add("loaded" if flags & {"follow", "gather"} else "no-loaded")
    if "dinosaur" not in flags: flags.add("no-dinosaur")
    if "menu" not in flags: flags.add("no-menu")
    if flags >= {"fullwin", "window"} or flags >= {"small-window", "window"}: flags.add("keeping")
    if "controls" not in flags: flags.add("no-controls")
    flags.add("scaled" if "controls" in flags or flags >= {"window", "small-window"} else "no-scaled")
    if "small-window" not in flags: flags.add("no-small-window")
    if "offered" not in flags: flags.add("no-offered")
    if "native" not in flags: flags.add("no-native")
    if "ownx" not in flags: flags.add("no-ownx")
    if "fullwin" not in flags: flags.add("no-fullwin")
    if "memory" not in flags: flags.add("no-memory")
    if "fades" not in flags: flags.add("no-fades")
    if "own-full" not in flags: flags.add("no-own-full")
    if flags & {"window", "ownx"}: flags.add("watch")
    if flags & {"bars", "left"}: flags.add("small")
    archive = g["archive"]
    flags.add("bare" if archive.endswith(".exe") else "archived")
    flags.add("rar" if archive.endswith(".rar") else "no-rar")
    var = re.sub(r"[^A-Z0-9]", "", name.upper())
    if var[0].isdigit(): var = "G" + var
    names = g["files"]
    files = [(sha(f"{d}/{n}"), n) for n in names]
    extra = [p for f, p in (("rar", "libarchive"), ("inno", "innoextract"), ("xdo", "xdotool"), ("watch", "xwayland"), ("window", "zenity"), ("server", "bash"), ("server", "iproute2"), ("midi", "fluidsynth")) if f in flags]
    if kind == "setup": extra = extra
    deb = ["libarchive-tools" if "rar" in flags else "7zip"] + (["xdotool"] if "xdo" in flags else []) + (["gcc", "libx11-dev"] if "built" in flags else []) + (["innoextract"] if "inno" in flags else []) + (["xwayland"] if "watch" in flags else []) + (["gcc-mingw-w64-i686"] if "loaded" in flags else []) + (["gcc-mingw-w64-i686", "libxext-dev"] if "controls" in flags else []) + (["libxrandr-dev"] if "cover" in flags else []) + (["libxcomposite-dev"] if "keeping" in flags else []) + (["zenity"] if "window" in flags else []) + (["iproute2"] if "server" in flags else []) + (["fluidsynth", "fluid-soundfont-gm"] if "midi" in flags else []) + (["mesa-vulkan-drivers:i386", "curl"] if "dxvk" in flags else [])
    fed = [{"libarchive-tools": "bsdtar", "xwayland": "xorg-x11-server-Xwayland", "mesa-vulkan-drivers:i386": "mesa-vulkan-drivers.i686", "iproute2": "iproute", "libx11-dev": "libX11-devel", "gcc-mingw-w64-i686": "mingw32-gcc", "libxext-dev": "libXext-devel", "libxrandr-dev": "libXrandr-devel", "libxcomposite-dev": "libXcomposite-devel"}.get(x, x) for x in deb]
    arch = [{"libarchive-tools": "libarchive", "xwayland": "xorg-xwayland", "mesa-vulkan-drivers:i386": "lib32-vulkan-icd-loader", "libx11-dev": "libx11", "gcc-mingw-w64-i686": "mingw-w64-gcc", "libxext-dev": "libxext", "libxrandr-dev": "libxrandr", "libxcomposite-dev": "libxcomposite", "fluid-soundfont-gm": "soundfont-fluid"}.get(x, x) for x in deb]
    other = "`bsdtar` for the archive" if "rar" in flags else "`7z` (or `bsdtar`) for the archive" if "archived" in flags else "`7z`"
    if "archived" not in flags:
        deb, fed, arch = ([x for x in l if x != "7zip"] for l in (deb, fed, arch))
        other = ""
    more = {"xdo": "`xdotool`", "built": "`gcc` with the headers of X11", "inno": "`innoextract`", "watch": "`Xwayland`", "window": "`zenity`", "loaded": "`i686-w64-mingw32-gcc`", "controls": "`i686-w64-mingw32-gcc`", "dxvk": "a 32-bit Vulkan driver", "server": "`ip` (iproute2)", "midi": "`fluidsynth` with a sound font"}
    other = ", ".join([x for x in [other] if x] + [t for f, t in more.items() if f in flags]) or "nothing else"
    size = sum(os.path.getsize(f"{d}/{n}") for n in names)
    program = g["exe"]
    overrides = ";d3d9=n" if "dxvk" in flags else ""
    w = lambda s: "\n".join("  " + x for x in s.strip("\n").split("\n"))
    own = g.get("owner", "Scott Cawthon")
    v = dict(
        NAME=name, TITLE=title, QTITLE=q(title), NIXTITLE=nixq(title), METATITLE=title.replace('"', ""), YEAR=str(g["year"]), VAR=var,
        FOLDER=g["folder"], ARCHIVE=archive, QARCHIVE=q(archive),
        FILES="\n".join("  " + q(f"{s} {n}") for s, n in files),
        FILETABLE="\n".join(f"| `{n}` | `{s}` |" for s, n in files),
        QEXE=q(program), QSETUP=q(g.get("setup", "")), QINSTDIR=q(g.get("instdir", "")), OVERRIDES=overrides,
        DXVKSHA=DXVK, DXVKHASH="sha256-" + base64.b64encode(bytes.fromhex(DXVK)).decode(),
        INNO=g.get("inno", "").strip("\n"), SETUPTEXT="\n".join(f"  echo {q('  ' + t)}" for t in g.get("setuptext", [])),
        MODEW=str(g.get("mode", (4, 3))[0]), MODEH=str(g.get("mode", (4, 3))[1]),
        QWMCLASS=q(g.get("wmclass", program.split("/")[-1].lower())), NIXWMCLASS=nixq(g.get("wmclass", program.split("/")[-1].lower())),
        DESKTOPCLASS=name if "rename" in flags else g.get("wmclass", program.split("/")[-1].lower()), DEFAULTMODE=g.get("mode_default", "alone"), QONLINE=q(g.get("online", "")), SEARCHMORE=q("|" + name) if "rename" in flags else "",
        FADES="\n".join(f"{at} {old.hex()} {new.hex()}" for at, old, new in fades.changes(f"{d}/{program}")) if "fades" in flags else "",
        HELP=helpfolder, HELPNOTE="the game may be in slow motion" if "gather" in flags else "the mouse may not work in the game",
        ARGS=" " + g["args"] if g.get("args") else "", COMMENT=g["comment"], NIXCOMMENT=nixq(g["comment"]),
        EXTRACOPY=(' "$here/fonts"' if "font" in flags else "") + (' "$here/bars.c"' if "bars" in flags else "") + (' "$here/frame.c"' if "window" in flags else "") + (' "$here/cover.c"' if "cover" in flags else "") + (' "$here/fit.c"' if "native" in flags else "") + (' "$here/controls"' if "controls" in flags else "") + (' "$here/' + helpfolder + '"' if "loaded" in flags else ""),
        EXTRAPATH="".join(" " + x for x in extra), EXTRASRC=(" ./fonts" if "font" in flags else "") + (" ./bars.c" if "bars" in flags else "") + (" ./frame.c" if "window" in flags else "") + (" ./cover.c" if "cover" in flags else "") + (" ./fit.c" if "native" in flags else "") + (" ./controls" if "controls" in flags else "") + (" ./" + helpfolder if "loaded" in flags else ""),
        EXTRAWRAP=(f" --set {var}_DXVK $out/share/{name}/d3d9.dll" if "dxvk" in flags else "") + (f" --set {var}_FONTS $out/share/{name}/fonts" if "font" in flags else "") + (f" --set {var}_BARS $out/libexec/{name}/bars" if "bars" in flags else "") + (f" --set {var}_FRAME $out/libexec/{name}/frame.so" if "window" in flags else "") + (f" --set {var}_FIT $out/libexec/{name}/fit.so" if "native" in flags else "") + (f" --set {var}_COVER $out/libexec/{name}/cover" if "cover" in flags else "") + (f" --set {var}_CONTROLS ${{controls}}/controls.exe --set {var}_HOLES $out/libexec/{name}/holes" if "controls" in flags else "") + (f" --set {var}_HELPER ${{helper}}" if "loaded" in flags else "") + (f" --set {var}_SOUNDFONT ${{soundfont-generaluser-gs}}/share/soundfonts/GeneralUser-GS.sf2" if "midi" in flags else ""), EXTRALIBS=(" libxext" if "controls" in flags else "") + (" libxrandr" if "cover" in flags else "") + (" libxcomposite" if "keeping" in flags else ""), COVERLIBS=" -lXcomposite" if "keeping" in flags else "", ALONE=" ${screen_pid:+alone}" if "watch" in flags else "", PICTUREW=str(g.get("picture", g.get("mode", (4, 3)))[0]), PICTUREH=str(g.get("picture", g.get("mode", (4, 3)))[1]), OLDNAME=g.get("oldname", ""), VERSION=str(g.get("version", "")), HOSTS=('HOSTS="$data/hosts" ' if "oldname" in flags else "") + ('CONTROLS="$controls" HOLES="$holes" ' if "controls" in flags else ""), QWINTITLE=q(g.get("wintitle", title)), CONTROLARGS=f' "$window" {q(g.get("wintitle", title))} "$wmclass"' if "controls" in flags else "", FITNOTE="the picture is stretched" if "controls" in flags else "what the game shows while it fades is small and in a corner", MOUNT=" --mount" if "oldname" in flags else "", MOREX=' "${more[@]}"' if "scaled" in flags else "", SMALL=g.get("small", "640x480"), WINDOWMODE=" alone" if "server" in flags else "", WINDOWTEXT=g.get("windowtext", ""), CHOOSE=" choose" if "window" in flags else "",
        QZIPTITLE=q(title.replace(":", "").replace("/", "-").replace("™", "")), QZIPUSAGE="'Usage: ./make-zip " + q(archive).replace("'", "'\\''") + "|Game [FOLDER]'",
        ADDS="\n".join(f"add {s} {q(n)}" for s, n in files),
        ANDMOVE=" and moves it to the middle" if "moving" in flags else "",
        UNPACKER="`bsdtar`" if "rar" in flags else "`7z`",
        ABOUT=g["about"], INTROEXTRA=g.get("introextra", ""), DISK=f"{max(1, round((size * (2 if kind != 'copy' else 1) / 1e9 + 0.35) * 10)) / 10:g} GB",
        DEBPKGS=" ".join(deb), FEDPKGS=" ".join(fed), ARCHPKGS=" ".join(arch), OTHERPKGS=other,
        WINDOWS=g.get("windows", f"Unpack the file and start `{program}`." if "archived" in flags else f"Just start `{program}`."),
        CONTROLS=g["controls"].strip(), HOWEXTRA=g.get("how", "").strip(), TROUBLE="".join(f"- {t}\n" for t in g.get("trouble", [])),
        OWNER=own, INNOTEXT=g.get("innotext", ""), FONTTEXT=g.get("fonttext", ""))
    out = projects + name
    os.makedirs(out + "/nix", exist_ok=True); os.makedirs(out + "/.github/workflows", exist_ok=True)
    def put(path, text, mode=0o644):
        open(f"{out}/{path}", "w").write(text); os.chmod(f"{out}/{path}", mode)
    launcher = fill(T("launcher"), flags, v)
    if "font" in flags:
        launcher = launcher.replace('WINE="${WINE:-wine}"', f'fonts="${{{var}_FONTS:-$here/fonts}}"\nWINE="${{WINE:-wine}}"', 1)
    put(name, launcher, 0o755)
    put("package.nix", fill(T("package.nix"), flags, v))
    put("flake.nix", fill(T("flake.nix"), flags, v)); put("nix/module.nix", fill(T("module.nix"), flags, v))
    put("make-zip", fill(T("make-zip"), flags, v), 0o755); put(".gitignore", T("gitignore")); put("LICENSE", T("LICENSE"))
    put(".github/workflows/build.yml", T("build.yml")); put("flake.lock", T("flake.lock"))
    readme = fill(T("README.md"), flags, v)
    put("README.md", "\n\n".join(p if re.match(r"[-|`#<]|```", p) or "```" in p or "\n- " in p or "\n|" in p or re.search(r"·", p) else textwrap.fill(p, 100, break_long_words=False, break_on_hyphens=False) for p in readme.rstrip("\n").split("\n\n")) + "\n")
    shutil.copy(f"{here}/icons/{name}.png", out + "/icon.png")
    if "bars" in flags: put("bars.c", T("bars.c"))
    if "window" in flags: put("frame.c", fill(T("frame.c"), flags, v))
    if "cover" in flags: put("cover.c", fill(T("cover.c"), flags, v))
    if "native" in flags: put("fit.c", T("fit.c"))
    if "controls" in flags:
        os.makedirs(out + "/controls", exist_ok=True)
        for n in ("controls.c", "holes.c"): put("controls/" + n, T("controls/" + n))
    if "loaded" in flags:
        os.makedirs(f"{out}/{helpfolder}", exist_ok=True)
        put(helpfolder + "/start.c", fill(T("mouse/start.c"), flags, v))
        put(f"{helpfolder}/{helpfolder}.c", fill(T("draw/draw.c" if "gather" in flags else "mouse/old.c" if "old-engine" in flags else "mouse/mouse.c"), flags, v))
    if "font" in flags:
        os.makedirs(out + "/fonts", exist_ok=True)
        for f in os.listdir(f"{here}/fonts"): shutil.copy(f"{here}/fonts/{f}", out + "/fonts/")
    print(name)

if __name__ == "__main__":
    want = sys.argv[1:]
    for g in GAMES:
        if not want or g["name"] in want: make(g)
