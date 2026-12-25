#!/usr/bin/env python3
"""Schaltet vanilla-Dateien ab, indem es gleichnamige leere Dateien in den Mod schreibt.

HoI4 lädt bei gleichem Pfad nur die Datei des Mods. Eine leere Datei entfernt also den
vanilla-Inhalt, ohne dass Spieldateien von Paradox im Repo landen. Was in KEEP steht,
bleibt vanilla. Nur für Ordner benutzen, auf deren Inhalt keine andere Datei verweist:
Fokusse, Entscheidungen und Events zu entfernen lässt das Spiel abstürzen (docs/OVERRIDES.md).
Ordner, aus denen gar nichts bleibt, stehen stattdessen als `replace_path`
in descriptor.mod.

Aufruf (nach jedem HoI4-Patch):
    python tools/stub_vanilla.py "<HoI4-Installationsordner>"           # schreiben
    python tools/stub_vanilla.py "<HoI4-Installationsordner>" --check   # nur melden

Liest im Spielordner nur Dateinamen. Exit 1, wenn --check Abweichungen findet.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "# Switched off on purpose, see docs/OVERRIDES.md. Written by tools/stub_vanilla.py\n"

# Ordner -> Dateien, die vanilla bleiben. Alles andere in dem Ordner wird abgeschaltet.
KEEP = {
    "common/ai_strategy": {
        "default.txt",
        "doctrines.txt",
        "generic_operation_strats.txt",
        "operatives_default.txt",
    },
    # 05 enthält Agenten, 07 Generals-Eigenschaften durch Armee-Ideen
    "common/on_actions": {
        "00_on_actions.txt",
        "05_lar_on_actions.txt",
        "07_nsb_on_actions.txt",
    },
}


def is_stub(path: Path) -> bool:
    return path.read_bytes().replace(b"\r\n", b"\n") == MARKER.encode()


def sync(game: Path, root: Path, write: bool, keep: dict[str, set[str]] = KEEP) -> list[str]:
    """Gleicht die leeren Dateien mit dem Spielordner ab und liefert alle Abweichungen."""
    changes = []
    for folder, kept in keep.items():
        vanilla = {p.name for p in (game / folder).glob("*.txt")}
        if not vanilla:
            raise SystemExit(f"Keine vanilla-Dateien in {game / folder}")
        changes += [f"fehlt in vanilla, steht aber in KEEP: {folder}/{name}"
                    for name in sorted(kept - vanilla)]
        for name in sorted(vanilla - kept):
            path = root / folder / name
            if path.exists():
                continue  # leere Datei oder eigene Überschreibung
            changes.append(f"neu abgeschaltet: {folder}/{name}")
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(MARKER, encoding="utf-8", newline="\r\n")
        for path in sorted((root / folder).glob("*.txt")):
            if is_stub(path) and path.name not in vanilla - kept:
                changes.append(f"überflüssig: {folder}/{path.name}")
                if write:
                    path.unlink()
    return changes


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--check"]
    if len(args) != 1:
        print(__doc__)
        return 2
    check = "--check" in sys.argv
    changes = sync(Path(args[0]), ROOT, write=not check)
    print("\n".join(changes) or "Keine Abweichungen.")
    return 1 if check and changes else 0


if __name__ == "__main__":
    sys.exit(main())
