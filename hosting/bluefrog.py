"""Install the Bespin Nights creation hook in a private operator checkout."""
import argparse
from pathlib import Path
import os
import tempfile

MANAGER = "src/server/zone/managers/player/creation/PlayerCreationManager.cpp"
ANCHOR = "\tplayerCreature->createChildObjects();\n"
GRANT = Path(__file__).with_suffix(".inc").read_text(encoding="utf-8")
MARK = "// Bespin Nights: one builder"
TEMPLATE = "object/tangible/terminal/terminal_character_builder.iff"


def patch(source):
    if source.count(ANCHOR) != 1:
        raise ValueError("Unexpected character creation layout")
    pos = source.index(ANCHOR) + len(ANCHOR)
    if not pos <= source.index("client->setPlayer(playerCreature);") < source.index("if (!doTutorial)"):
        raise ValueError("Unexpected creation order")
    if source.startswith(GRANT, pos) and source.count(TEMPLATE) == 1:
        return source
    if MARK in source or TEMPLATE in source:
        raise ValueError("Review the existing character builder grant first")
    return source[:pos] + GRANT + source[pos:]


def install(root, apply=False):
    root = Path(root)
    scripts = root/"bin/scripts"
    terminal = scripts/"object/tangible/terminal/terminal_character_builder.lua"
    if TEMPLATE not in terminal.read_text(encoding="utf-8"):
        raise ValueError("Missing builder registration")
    if TEMPLATE in (scripts/"managers/player_creation_manager.lua").read_text(encoding="utf-8"):
        raise ValueError("Remove duplicate grant from the starter list first")
    target = root/MANAGER
    if target.is_symlink():
        raise ValueError("Use a regular source file")
    raw = target.read_bytes()
    source = raw.decode("utf-8").replace("\r\n", "\n")
    result = patch(source)
    if result == source:
        return "Already installed"
    if not apply:
        return "Compatible layout. Pass --apply to install."
    data = result.encode("utf-8")
    if b"\r\n" in raw:
        data = data.replace(b"\n", b"\r\n")
    with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as tmp:
        tmp.write(data)
    path = Path(tmp.name)
    try:
        path.chmod(target.stat().st_mode)
        if target.read_bytes() != raw:
            raise RuntimeError("Source changed during installation")
        os.replace(path,target)
    finally:
        path.unlink(missing_ok=True)
    return "Installed. Review the diff and rebuild your private runtime."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mmocoreorb",type=Path)
    parser.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    print(install(args.mmocoreorb,args.apply))
