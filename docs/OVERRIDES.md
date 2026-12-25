# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `history/countries/` (ganzer Ordner, `replace_path`) | Vanilla-Länder sollen keine Armeen, Regierungen und Figuren mitbringen (#8) | 1.20.2.1 |
| `common/bookmarks/` (ganzer Ordner, `replace_path`) | Nur Paradis soll zur Wahl stehen (#8) | 1.20.2.1 |
| `history/states/` (ganzer Ordner, `replace_path`) | Marley besitzt die ganze Welt außer Paradis; reale Kernländer, Ansprüche und datierte Besitzwechsel entfallen (#9) | 1.20.2.1 |
| `history/states/543-Madagascar.txt` | Übergang: gehört Paradis. Wird von #14 ersetzt | 1.20.2.1 |

Die Dateien `history/countries/* - vanilla stub.txt` enthalten nur die Hauptstadt. Ohne sie stürzt das Spiel beim Laden ab, weil `replace_path` alle vanilla-Länder leert (getestet in #8). Nach einem HoI4-Patch neu erzeugen: `python tools/build_country_stubs.py "<HoI4-Installationsordner>"`.

Die übrigen State-Dateien erzeugt `python tools/world_gen/build_world.py "<HoI4-Installationsordner>"`. Wem welcher State gehört, steht in `tools/world_gen/world.csv`; eine neue Nation ist dort eine Zeile. Von Hand ändert man die Dateien nicht. Nach einem HoI4-Patch neu erzeugen. State 897 gehört den Titanen, bis #14 ihnen Land auf Paradis gibt. Danach die Zeile für 897 löschen, neu erzeugen und in `history/countries/TTN - Titans.txt` die Hauptstadt ändern.

Achtung: Küstenprovinzen nie in einen anderen State verschieben, ohne `map/buildings.txt` anzupassen. Das Spiel stürzt sonst beim Laden ab (getestet in #8).
