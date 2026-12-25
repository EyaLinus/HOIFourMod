# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `history/countries/` (ganzer Ordner, `replace_path`) | Vanilla-Länder sollen keine Armeen, Regierungen und Figuren mitbringen (#8) | 1.20.2.1 |
| `common/bookmarks/` (ganzer Ordner, `replace_path`) | Nur Paradis soll zur Wahl stehen (#8) | 1.20.2.1 |
| `history/states/` (ganzer Ordner, `replace_path`) | Marley besitzt die ganze Welt außer Paradis; reale Kernländer, Ansprüche und datierte Besitzwechsel entfallen (#9) | 1.20.2.1 |
| `history/states/543-Madagascar.txt` | Übergang: gehört Paradis. Wird von #14 ersetzt | 1.20.2.1 |
| `common/decisions/categories/00_decision_categories.txt` | Sperrt Entscheidungen mit Bezug zur echten Welt, siehe unten (#6) | 1.20.2.1 |
| `common/decisions/categories/00_formable_categories.txt` | Sperrt alle formbaren Nationen (#6) | 1.20.2.1 |

Die Dateien `history/countries/* - vanilla stub.txt` enthalten nur die Hauptstadt. Ohne sie stürzt das Spiel beim Laden ab, weil `replace_path` alle vanilla-Länder leert (getestet in #8). Nach einem HoI4-Patch neu erzeugen: `python tools/build_country_stubs.py "<HoI4-Installationsordner>"`.

Die übrigen State-Dateien erzeugt `python tools/world_gen/build_world.py "<HoI4-Installationsordner>"`. Wem welcher State gehört, steht in `tools/world_gen/world.csv`; eine neue Nation ist dort eine Zeile. Von Hand ändert man die Dateien nicht. Nach einem HoI4-Patch neu erzeugen. State 897 gehört den Titanen, bis #14 ihnen Land auf Paradis gibt. Danach die Zeile für 897 löschen, neu erzeugen und in `history/countries/TTN - Titans.txt` die Hauptstadt ändern.

Achtung: Küstenprovinzen nie in einen anderen State verschieben, ohne `map/buildings.txt` anzupassen. Das Spiel stürzt sonst beim Laden ab (getestet in #8).

## Abgeschaltete vanilla-Inhalte

Die vanilla-Länder besitzen seit #9 kein Land mehr und existieren damit nicht. Ihre Fokusbäume, Entscheidungen und Events bleiben als Dateien geladen, sind aber an ihre Tags gebunden und für Paradis, Marley und die Titanen unerreichbar. Überschrieben wird nur, was die Länder des Mods sonst sehen könnten.

**Fokusbäume und Entscheidungen nicht löschen.** Rund 470 andere vanilla-Dateien (Figuren, Ideen, Rüstungsfirmen, Texte) verweisen darauf. Im Test füllte das Löschen `error.log` mit 33.000 Zeilen, und das Spiel stürzte reproduzierbar in den ersten Januartagen 1936 ab.

Nach jedem HoI4-Patch `python tools/vanilla_reachable.py "<HoI4-Ordner>" decisions` ausführen. Es listet alle Entscheidungen, die ein Land des Mods noch erreichen kann. Neue mit Bezug zur echten Welt über ihre Kategorie sperren.

### Fokusbäume und Entscheidungen (#6)

| Bereich | Bleibt nutzbar | Gesperrt oder unerreichbar |
|---|---|---|
| Fokusbäume | `generic.txt`, der generische Baum für jedes Land ohne eigenen | alle Länder- und geteilten Bäume, über ihre Tags |
| Dauerfokusse | alle, sie sind generisch | nichts |
| Entscheidungen | Propaganda, Kriegsmaßnahmen, politische Aktionen, Wirtschaft, Ideologie-Wechsel, Krisen, Demobilisierung, Exilregierungen, Einfluss auf Subjects | per Tag: alle Länder-Entscheidungen. Per Kategorie: Rohstoffsuche (hätte Paradis den vanilla-Gummi auf Madagaskar angeboten), Flottenverträge, NATO, Suez- und Panamakanal, Burmastraße, Schiffskäufe, Agenten-Anwerbung nach Kontinenten, ausländische Rüstungsfirmen, formbare Nationen, Debug-Liste |
| Gesetze | alle, sie liegen in `common/ideas/` | nichts |

Gesperrte Kategorien stehen mit `always = no` in den beiden überschriebenen Dateien. Die Kategorien müssen definiert bleiben, weil die vanilla-Entscheidungen sie benutzen.
