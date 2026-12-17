"""Read-only preflight for an operator-provided Linux runtime. Never execute Lua."""
import os
import re
import sys
from pathlib import Path


def check(root):
    root = Path(root).resolve()
    errors = []
    exe = root / "core3"
    if not exe.is_file() or not os.access(exe, os.X_OK):
        errors.append("Missing executable core3")
    if not (root/"scripts").is_dir():
        errors.append("Missing scripts directory")
    config = root/"conf/config.lua"
    if not config.is_file():
        return errors + ["Missing conf/config.lua"]
    lua = re.sub(r"--.*", "", config.read_text(encoding="utf-8-sig"))
    path = re.search(r"""\bTrePath\s*=\s*["']([^"']+)["']""", lua)
    entries = re.search(r"\bTreFiles\s*=\s*\{([^}]*)\}", lua, re.S)
    if not path or not entries:
        return errors + ["Expected literal TrePath and TreFiles in config.lua"]
    folder = root/path[1]
    names = re.findall(r"""["']([^"']+\.tre)["']""", entries[1], re.I)
    if not names:
        errors.append("Empty archive list")
    for name in names:
        file = folder/name
        if not file.is_file() or not os.access(file,os.R_OK) or not file.stat().st_size:
            errors.append("Missing, empty or unreadable archive: "+name)
    return errors


if __name__ == "__main__":
    failures = check(sys.argv[1])
    if failures:
        sys.exit("\n".join(failures))
    print("Runtime layout passed. Database, client compatibility and login still require live tests.")
