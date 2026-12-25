# Testen

Es gibt drei Stufen. Claude-Threads schaffen nur Stufe 1 und 2, Stufe 3 macht der Maintainer lokal.

| Stufe | Wer | Wann | Dauer |
|---|---|---|---|
| 1. Lokale Checks | jeder, vor dem Push | immer | Sekunden |
| 2. CI (GitHub Actions) | automatisch | jeder PR | 1–5 min |
| 3. Spieltest | Maintainer | PRs mit Label `needs-playtest`, vor jedem Release | 5–30 min |

## Stufe 1: lokale Checks

```bash
python tools/check_mod.py              # Mod prüfen
python tools/paradis_map/validate.py --game HOI4_ORDNER   # Karte prüfen, nur bei Kartenänderungen
python -m unittest discover -s tools/tests   # Checker selbst testen
```

Empfohlen zusätzlich: VS Code mit der Extension **CWTools** (`tboby.cwtools-vscode`). Sie markiert falsche Scopes, unbekannte Effekte und fehlende Referenzen direkt im Editor.

## Stufe 2: CI

`.github/workflows/validate.yml` läuft bei jedem PR:

- **Mod-Checks** (blockierend): Klammern, Encoding, Lokalisierung, doppelte IDs, Präfixe, fehlende Loc-Keys, erfundene Effekte/Trigger/Modifier/DLC-Namen, `has_dlc` ohne `else`. Grenzen und Fehlalarme: `tools/vanilla/README.md`.
- **Karte** (blockierend): IDs, Farben, States, Strategic Regions, Mauerringe, Nachschub. Die CI kennt die Vanilla-Dateien nicht und prüft fehlende Zuordnungen deshalb nur auf der Insel. Vor Kartenänderungen zusätzlich lokal mit `--game` laufen lassen.
- **CWTools** (vorerst nur Hinweise): Scope- und Effekt-Validierung gegen die HoI4-Regeln. Wird blockierend, sobald sich gezeigt hat, dass die Regeln zum aktuellen Patch passen.

## Stufe 3: Spieltest (lokal)

### Einmalig einrichten
1. `.\tools\link-mod.ps1` ausführen (siehe README).
2. In den Steam-Startoptionen von HoI4 `-debug` eintragen. Damit gibt es Fehler-Popups und IDs im Tooltip.
3. Playlist im Launcher nur mit diesem Mod.
4. Einrichtung prüfen: Spiel starten, Konsole öffnen, `event aot_example.1` eingeben. Das Beispiel-Event erscheint.

### Ablauf pro PR (Smoke-Test, ca. 5 min)
1. PR-Branch auschecken: `git fetch && git switch <branch>`.
2. `error.log` löschen. Sie liegt im Ordner „Dokumente“ unter `Paradox Interactive\Hearts of Iron IV\logs\error.log`; HoI4 schreibt sie bei jedem Start neu.
3. Spiel starten, Land laden, das ausführen, was im PR unter „Spieltest“ steht.
4. Spiel beenden, `error.log` nach `aot` durchsuchen. Neue Einträge = PR nicht mergen, Log in den PR kopieren.
5. Ergebnis als PR-Kommentar: „Spieltest OK“ oder was kaputt war.

### Vor jedem Release (ca. 30 min)
- Neues Spiel ohne DLC-Inhalte (DLCs im Launcher deaktivieren) und einmal mit allen verfügbaren DLCs starten.
- Observe-Lauf (`observe`, Geschwindigkeit 5) bis mind. 1940: auf Abstürze, Freezes und Tagesdauer achten.
- Speichern, neu laden, weiterspielen.
- `error.log` leer bzgl. `aot`.

Ergebnisse in `docs/PLAYTEST_LOG.md` festhalten (Datum, Version, DLC-Stand, Befund).
