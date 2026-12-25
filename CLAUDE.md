# CLAUDE.md – Hinweise für Claude-Threads

Dieses Repo ist ein Hearts-of-Iron-IV-Mod (Paradox-Script, kein kompilierter Code).
Lies vor der Arbeit: `CONTRIBUTING.md` (Konventionen) und `docs/PIPELINE.md` (Ablauf).

## Was du kannst und was nicht

- Du kannst HoI4 **nicht starten**. Deine Prüfung endet bei `python tools/check_mod.py` und der CI.
- Sag im PR ehrlich, was ungetestet ist. „Checks grün“ heißt nicht „funktioniert im Spiel“.
- Bei Unsicherheit über Syntax oder Effekte: im HoI4-Wiki (hoi4.paradoxwikis.com, Seiten „Effect“, „Triggers“, „Scopes“) oder in vanilla-Dateien nachsehen, nicht raten. Gültige Namen stehen in `tools/vanilla/` (grep). Wenn du nicht nachsehen kannst, schreib es als offenen Punkt in den PR.

## Regeln

1. Arbeite nur am Issue deines Threads. Ein Branch, ein Draft-PR.
2. Branch-Namen: `feat/<issue-nr>-<kurz>`, `fix/<issue-nr>-<kurz>`, `docs/...`, `chore/...`. Gibt die Umgebung einen Branch vor (`claude/...`), gilt der.
3. Präfix `aot` für alle neuen IDs. Keine vanilla-Dateien überschreiben, ohne es in `docs/OVERRIDES.md` zu begründen.
4. Jeder `has_dlc`-Block braucht einen `else`-Fallback.
5. Neue Loc-Keys immer in `localisation/english/` **und** `localisation/german/`. Dateien mit BOM anlegen.
6. Vor jedem Push: `python tools/check_mod.py` und `python -m unittest discover -s tools/tests` (einmalig vorher: `pip install -r tools/paradis_map/requirements.txt`).
7. Fülle im PR den Abschnitt „Spieltest“ aus: was der Maintainer im Spiel konkret prüfen soll (Konsolenbefehle, Tag, Datum).
8. Du darfst PRs selbst mergen (Squash), wenn der blockierende CI-Check auf dem aktuellen Stand von `main` grün ist und die Commit-Metadaten nur neutrale Adressen (`noreply`) enthalten. Ungetestetes Gameplay bekommt das Label `needs-playtest`; der Maintainer testet gesammelt.
9. Das Repo ist öffentlich: keine Namen, E-Mails, PC-Pfade oder privaten Links, auch nicht in PR-Texten und Commit-Metadaten.
10. Namen, Jahre und Schreibweisen nur aus `docs/lore.md` nehmen. Fehlt etwas, dort im selben PR ergänzen.
11. Keine Spieldateien von Paradox einchecken, außer den in `docs/OVERRIDES.md` begründeten Überschreibungen.

## Nützliche Konsolenbefehle für Testanweisungen

- `debug` – Debug-Modus (IDs im Tooltip)
- `tag <TAG>` – Land wechseln
- `event <id>` – Event auslösen, z. B. `event aot_intro.1`
- `focus.autocomplete` – Fokusse sofort fertig
- `observe` – KI spielt alle Länder
- `reload <datei>` – Datei neu laden, z. B. Lokalisierung
