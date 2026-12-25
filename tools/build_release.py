#!/usr/bin/env python3
"""Baut dist/<modname>-<version>.zip mit nur den Dateien, die ins Spiel gehören.

Aufruf: python tools/build_release.py v0.2.0
Das ZIP enthält den Mod-Ordner plus eine .mod-Datei für den Launcher.
Upload auf Steam Workshop / Paradox Mods passiert danach manuell über den Launcher.
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_FOLDER = "aot_mod"  # Ordnername im Paradox-mod-Verzeichnis
GAME_DIRS = ["common", "events", "history", "interface", "gfx", "localisation",
             "map", "music", "sound", "portraits", "script_enums"]
EXTRA_FILES = ["descriptor.mod", "thumbnail.png", "LICENSE"]


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "v0.0.0-dev"
    version = tag.lstrip("v")
    descriptor = (ROOT / "descriptor.mod").read_text(encoding="utf-8")
    descriptor = re.sub(r'^version=".*"', f'version="{version}"', descriptor, flags=re.M)

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / f"{MOD_FOLDER}-{version}.zip"
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for d in GAME_DIRS:
            for f in sorted((ROOT / d).rglob("*")):
                if f.is_file() and f.name != ".gitkeep":
                    zf.write(f, f"{MOD_FOLDER}/{f.relative_to(ROOT).as_posix()}")
                    count += 1
        for name in EXTRA_FILES:
            f = ROOT / name
            if name == "descriptor.mod":
                zf.writestr(f"{MOD_FOLDER}/descriptor.mod", descriptor)
            elif f.exists():
                zf.write(f, f"{MOD_FOLDER}/{name}")
        zf.writestr(f"{MOD_FOLDER}.mod", descriptor + f'path="mod/{MOD_FOLDER}"\n')
    print(f"{out.relative_to(ROOT)}: {count} Dateien, Version {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
