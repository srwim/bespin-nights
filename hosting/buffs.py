"""Apply private Bespin Nights menu extensions to an existing Core3 source tree."""
import argparse
import re
from pathlib import Path

MENU = "bin/scripts/object/tangible/terminal/terminal_character_builder.lua"
HANDLER = "src/server/zone/managers/sui/SuiManager.cpp"
MANAGER = "src/server/zone/managers/player/PlayerManagerImplementation.cpp"
LUA_ANCHOR = '\t\t\t"Enhance Character", "enhance_character",'
CPP_ANCHOR = '\t\t\t} else if (templatePath == "enhance_character") {'
HEADER = '#include "server/zone/objects/creature/CreatureObject.h"'
LUA = '''			"Free buffs",
			{
				"All buffs", "bn_all",
				"Doctor - Janta (6)", "bn_doctor",
				"Dancer - Mind", "bn_dance",
				"Musician - Focus and Willpower", "bn_music",
				"Squad Leader - solo", "bn_squad"
			},
'''
INCLUDE = '#include "server/zone/objects/creature/buffs/Buff.h"\n'


def prepare(menu, cpp, manager):
    # Read the target build's identifiers rather than assigning new stacking slots.
    pairs = re.findall(r'doEnhanceCharacter\((0x[0-9a-fA-F]+),\s*player,[^\n]*?BuffType::(MEDICAL|PERFORMANCE),\s*(\d)\)', manager)
    effects = {int(i): crc for crc, kind, i in pairs
               if kind == ("MEDICAL" if int(i) < 6 else "PERFORMANCE")}
    if len(pairs) != 9 or set(effects) != set(range(9)) or len(set(effects.values())) != 9:
        raise ValueError("Expected nine distinct Core3 attribute effects")
    block = Path(__file__).with_suffix(".inc").read_text(encoding="utf-8").replace(
        "BN_EFFECT_IDS", ", ".join(effects[i] for i in range(9)))
    if any(text.count(anchor) != 1 for text, anchor in
           [(menu,LUA_ANCHOR),(cpp,CPP_ANCHOR),(cpp,HEADER)]):
        raise ValueError("Unsupported Core3 menu or handler layout")
    if LUA + LUA_ANCHOR in menu and block + CPP_ANCHOR in cpp and INCLUDE in cpp:
        return menu, cpp
    if '"bn_' in menu or '"bn_' in cpp:
        raise ValueError("Existing partial or edited installation. Review before updating.")
    if INCLUDE not in cpp:
        cpp = cpp.replace(HEADER, INCLUDE + HEADER)
    return menu.replace(LUA_ANCHOR,LUA+LUA_ANCHOR), cpp.replace(CPP_ANCHOR,block+CPP_ANCHOR)


def install(root, apply):
    paths = [root/p for p in (MENU,HANDLER,MANAGER)]
    if any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("Expected three regular files in MMOCoreORB")
    originals = [p.read_bytes() for p in paths]
    inputs = [b.decode("utf-8").replace("\r\n","\n") for b in originals]
    outputs = prepare(*inputs)
    if tuple(inputs[:2]) == outputs:
        return "Already installed"
    if not apply:
        return "Compatible. Re-run with --apply to install."
    if any(p.read_bytes() != old for p,old in zip(paths,originals)):
        raise RuntimeError("Checkout changed during preflight")
    try:
        for path,raw,text in zip(paths,originals,outputs):
            path.write_bytes((text.replace("\n","\r\n") if b"\r\n" in raw else text).encode())
    except OSError:
        for path,raw in zip(paths[:2], originals[:2]):
            path.write_bytes(raw)
        raise
    return "Installed. Review both files and rebuild."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    print(install(args.root,args.apply))
