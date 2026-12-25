# vanilla-Referenzlisten

Namen aller Effekte, Trigger, Modifier und DLCs, gegen die `tools/check_mod.py` prüft.
Die HoI4-Version steht im Kopf jeder Datei. Die Listen enthalten nur Namen, keine vanilla-Dateien.

**Nach einem HoI4-Patch neu erzeugen** (liest nur, ändert nichts am Spiel):

```bash
python tools/build_vanilla_lists.py "<HoI4-Installationsordner>"
```

## Der Checker meldet einen Befehl, den es wirklich gibt?

Die Spieldokumentation hat einzelne Lücken. Kommt der Name nachweislich in einer vanilla-Datei vor,
trage ihn mit Fundstelle in `extra.txt` ein. Nur „steht im Wiki“ oder „müsste es geben“ reicht nicht.

## Was nicht geprüft wird

- Parameter und Werte bekannter Befehle (z. B. ob ein Fokus oder eine Idee existiert)
- ob ein Befehl im aktuellen Scope erlaubt ist
- Tippfehler in Strukturschlüsseln wie `available` oder `completion_reward`
- Einheiten-, Technologie- und Interface-Werte
- `has_dlc` außerhalb von `if`, z. B. in `available` oder `allowed`: Dort gibt es kein `else`,
  der Fallback muss im Review geprüft werden
