# The Windows games: what gen-wine.py needs to know about each.
# "dir" is the folder with the original files below ~/.cache/scott/src.
def G(name, title, year, folder, dir, files, comment, about, controls, flags=(), **k):
    d = dict(name=name, title=title, year=year, folder=folder, dir=dir, files=files if isinstance(files, list) else [files],
             comment=comment, about=about, controls=controls, flags=list(flags), archive=k.pop("archive", dir + ".7z"))
    d["exe"] = k.pop("exe", d["files"][0])
    d.update(k)
    return d

CLICKTEAM = ["Click Next, and Next again. Leave the folder as it is; answer Yes if it asks to create it.",
             "Click Start, and at the end Exit."]
OLDSETUP = ["Click the button Setup, then OK. Leave the folder as it is.", "Answer Yes if it asks to create the folder, and click Quit Installer at the end."]
FONT = """**The font.** The game writes its text with the font *WST_Czec*, which came with some old programs and
isn't part of Windows or Wine; without it, the text is only made of symbols. `fonts` has a stand-in
with that name, made from Liberation Sans Bold."""
from games_wine_list import GAMES
