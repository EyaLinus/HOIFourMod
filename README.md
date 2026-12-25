# AoT Mod für Hearts of Iron IV (Arbeitstitel)

Ein Total-Conversion-/Overhaul-Mod für den aktuellen HoI4-Patch.
**Ohne DLC spielbar**, mit zusätzlichem Content, wenn DLCs vorhanden sind (`has_dlc`-Weichen mit Fallback).

> Status: Grundgerüst. Geplante Arbeit steht in den [Issues](../../issues).

## Schnellstart (lokal spielen und testen)

1. Git LFS einmalig aktivieren (`git lfs install`), dann das Repo klonen.
2. Mod mit dem Spiel verknüpfen (einmalig, PowerShell):
   ```powershell
   .\tools\link-mod.ps1
   ```
   Das legt eine Verknüpfung (Junction) im Paradox-`mod`-Ordner an. Änderungen im Repo sind sofort im Spiel.
3. Im Paradox-Launcher eine Playlist mit nur diesem Mod anlegen und starten.
4. Vor jedem Push: `python tools/check_mod.py`

Details zum Testen: [docs/TESTING.md](docs/TESTING.md)

## Ordnerstruktur

| Ordner | Inhalt |
|---|---|
| `common/` | Fokusbäume, Ideen, Entscheidungen, Scripted Effects/Triggers … |
| `events/` | Events, eine Datei pro Namespace |
| `history/` | Startzustände von Ländern und Staaten |
| `localisation/<sprache>/` | Texte, UTF-8 **mit BOM**, `*_l_<sprache>.yml` |
| `gfx/`, `interface/` | Grafiken (`.dds`) und ihre Definitionen (`.gfx`, `.gui`) |
| `tools/` | Checks, Release-Build, Hilfsskripte (nicht im Release) |
| `docs/` | Projekt-Doku (nicht im Release) |

## Mitarbeiten

- Regeln und Konventionen: [CONTRIBUTING.md](CONTRIBUTING.md)
- Workflow mit Claude Projects, Branches und Releases: [docs/PIPELINE.md](docs/PIPELINE.md)
- Hinweise für Claude: [CLAUDE.md](CLAUDE.md)

## Lizenz

Noch offen: Lizenz für Code und eigene Assets. Fremd-Assets nur mit kompatibler Lizenz, Herkunft in `docs/ASSET_CREDITS.md`.
