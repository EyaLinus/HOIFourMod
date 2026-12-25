# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `history/countries/` (ganzer Ordner, `replace_path`) | Vanilla-Länder sollen keine Armeen, Regierungen und Figuren mitbringen (#8) | 1.20.2.1 |
| `common/bookmarks/` (ganzer Ordner, `replace_path`) | Nur Paradis soll zur Wahl stehen (#8) | 1.20.2.1 |
| `history/states/` (ganzer Ordner, `replace_path`) | Marley besitzt die ganze Welt außer Paradis; reale Kernländer, Ansprüche und datierte Besitzwechsel entfallen (#9) | 1.20.2.1 |
| `history/states/543-Madagascar.txt` | Übergang: gehört Paradis. Wird von #14 ersetzt | 1.20.2.1 |
| `common/national_focus/` (81 leere Dateien) | Kein Länder-Fokusbaum mehr (#6) | 1.20.2.1 |
| `common/decisions/` (84 leere Dateien) | Keine Länder-Entscheidungen mehr (#6) | 1.20.2.1 |
| `common/decisions/categories/` (ganzer Ordner, `replace_path`) | Eigene Liste der Kategorien, siehe unten (#6) | 1.20.2.1 |

Die Dateien `history/countries/* - vanilla stub.txt` enthalten nur die Hauptstadt. Ohne sie stürzt das Spiel beim Laden ab, weil `replace_path` alle vanilla-Länder leert (getestet in #8). Nach einem HoI4-Patch neu erzeugen: `python tools/build_country_stubs.py "<HoI4-Installationsordner>"`.

Die übrigen State-Dateien erzeugt `python tools/world_gen/build_world.py "<HoI4-Installationsordner>"`. Wem welcher State gehört, steht in `tools/world_gen/world.csv`; eine neue Nation ist dort eine Zeile. Von Hand ändert man die Dateien nicht. Nach einem HoI4-Patch neu erzeugen. State 897 gehört den Titanen, bis #14 ihnen Land auf Paradis gibt. Danach die Zeile für 897 löschen, neu erzeugen und in `history/countries/TTN - Titans.txt` die Hauptstadt ändern.

Achtung: Küstenprovinzen nie in einen anderen State verschieben, ohne `map/buildings.txt` anzupassen. Das Spiel stürzt sonst beim Laden ab (getestet in #8).

## Abgeschaltete vanilla-Inhalte

Zwei Methoden:

- **Leere Dateien:** Der Mod legt eine Datei mit demselben Namen an, die nur einen Kommentar enthält. HoI4 lädt dann diese statt der vanilla-Datei. Gilt für Ordner, in denen Generisches bleiben soll. So müssen keine Spieldateien von Paradox ins Repo. Angelegt werden sie von `tools/stub_vanilla.py`, dort steht auch die Liste der Dateien, die bleiben.
- **`replace_path`:** Der ganze vanilla-Ordner fällt weg. Gilt, wenn daraus nichts gebraucht wird.

Nach jedem HoI4-Patch `python tools/stub_vanilla.py "<HoI4-Ordner>"` ausführen. Neue Länderdateien von Paradox werden dabei gemeldet und abgeschaltet.

### Fokusbäume und Entscheidungen (#6)

| Bereich | Bleibt | Weg |
|---|---|---|
| Fokusbäume | `generic.txt` (generischer Baum für jedes Land ohne eigenen), `00_titlebar_styles.txt` | alle Länder- und geteilten Bäume |
| Dauerfokusse | alle, sie sind generisch | nichts |
| Entscheidungen | Propaganda, Kriegsmaßnahmen, politische Aktionen, Wirtschaft, Ideologie-Wechsel, Krisen, Demobilisierung, Exilregierungen, Einfluss auf Subjects | alle Länderdateien, Rohstoffsuche (hätte Paradis den vanilla-Gummi auf Madagaskar angeboten), Flottenverträge, Formables, Agenten-Anwerbung nach Kontinenten, ausländische Rüstungsfirmen, Debug-Liste |
| Kategorien | nur die für die Entscheidungen oben | alle anderen |
| Gesetze | alle, sie liegen in `common/ideas/` und sind nicht betroffen | nichts |

`_generic_decisions.txt` bleibt vanilla, enthält aber auch Suez- und Panamakanal, Burmastraße und Schiffskäufe bei vanilla-Ländern. Deren Kategorien sind in `aot_decision_categories.txt` mit `always = no` gesperrt.
