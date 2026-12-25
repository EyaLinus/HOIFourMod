# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `history/countries/` (ganzer Ordner, `replace_path`) | Vanilla-Länder sollen keine Armeen, Regierungen und Figuren mitbringen (#8) | 1.20.2.1 |
| `common/bookmarks/` (ganzer Ordner, `replace_path`) | Nur Paradis soll zur Wahl stehen (#8) | 1.20.2.1 |
| `history/states/` (ganzer Ordner, `replace_path`) | Marley besitzt die ganze Welt außer Paradis; reale Kernländer, Ansprüche und datierte Besitzwechsel entfallen (#9) | 1.20.2.1 |
| `common/decisions/MON.txt` | Leer. Marley besitzt die Mongolei und könnte sonst Ulan Bator umbenennen (#6) | 1.20.2.1 |
| `common/decisions/categories/00_decision_categories.txt` | Sperrt Entscheidungen mit Bezug zur echten Welt, siehe unten (#6) | 1.20.2.1 |
| `common/decisions/categories/00_formable_categories.txt` | Sperrt alle formbaren Nationen (#6) | 1.20.2.1 |
| `common/ai_strategy_plans/` (ganzer Ordner, `replace_path`) | Nur Pläne für vanilla-Länder (#7) | 1.20.2.1 |
| `common/ai_strategy/` (46 leere Dateien) | KI-Strategien der vanilla-Länder (#7) | 1.20.2.1 |
| `common/on_actions/` (15 leere Dateien) | Verändern beim Start Staaten, Kernländer und Ideen der echten Welt (#7) | 1.20.2.1 |
| `tests/austria.txt`, `tests/spain.txt` | Leer. Debug-Tests von Paradox, die jeden Tag in `error.log` schreiben (#7) | 1.20.2.1 |
| `map/provinces.bmp`, `map/definition.csv` | Madagaskar ist auf rund das Fünffache der Fläche vergrößert und in 365 Provinzen geteilt, 69 Seeprovinzen davor sind verschoben (#14) | 1.20.2.1 |
| `map/unitstacks.txt`, `map/buildings.txt` | Positionen für die neuen Provinzen und States, ohne sie stürzt das Spiel ab (#14) | 1.20.2.1 |
| `map/supply_nodes.txt`, `map/railways.txt` | 5 Versorgungsknoten und 4 Strecken auf Paradis angehängt, der Rest ist vanilla (#14) | 1.20.2.1 |
| `map/heightmap.bmp`, `map/terrain.bmp`, `map/rivers.bmp`, `map/trees.bmp`, `map/world_normal.bmp`, `map/terrain/colormap_rgb_cityemissivemask_a.dds` | Höhen, Texturen, Flüsse, Bäume und Farben der vergrößerten Insel; außerhalb der Insel gleicht jedes Pixel vanilla, das prüft der Export (#15). `map/cities.bmp` bleibt vanilla | 1.20.2.1 |
| `map/strategicregions/181-Madgascar.txt` | Neue Provinzen der Insel (#14) | 1.20.2.1 |
| `common/technology_tags/00_technology.txt` | Neun Reiter (Panzer, Marine, Luftwaffe, dazu zwei Doktrinen) sind gesperrt, bis `aot_basement_reached` gesetzt ist. Es gibt keinen Weg, einen Reiter ohne diese Datei zu sperren (#20) | 1.20.2.1 |
| `common/technologies/infantry.txt` | Fallschirmjäger, Marines, Gebirgsjäger und Rangers sind gesperrt, Paradis hat dafür ODM-Infanterie. Vier Zeilen geändert, Rest vanilla (#20) | 1.20.2.1 |
| `common/script_enums.txt` | Acht eigene Ausrüstungstypen ergänzt, sonst vanilla. Ohne den Eintrag meldet das Spiel `equipment_bonus` auf `aot_odm_equipment` als Fehler (getestet), das Tuning (#19) braucht ihn. Nach einem Patch die vanilla-Datei neu nehmen und den AoT-Block wieder einfügen (#18) | 1.20.2.1 |
| Loc-Schlüssel in `localisation/*/replace/aot_units_vanilla_l_*.yml` | `infantry`, `cavalry`, `anti_tank_brigade` und `anti_tank_equipment*` heißen Garrison, Scout Cavalry und Cannons; nur Texte, keine Werte (#18) | 1.20.2.1 |
| Loc-Schlüssel in `localisation/*/replace/aot_paradis_map_l_*.yml` | Orte mit alter Provinz-ID und die Strategic Region sollen nicht nach Madagaskar heißen (#14) | 1.20.2.1 |

Die Dateien `history/countries/* - vanilla stub.txt` enthalten nur die Hauptstadt. Ohne sie stürzt das Spiel beim Laden ab, weil `replace_path` alle vanilla-Länder leert (getestet in #8). Nach einem HoI4-Patch neu erzeugen: `python tools/build_country_stubs.py "<HoI4-Installationsordner>"`.

Die übrigen State-Dateien erzeugt `python tools/world_gen/build_world.py "<HoI4-Installationsordner>"`. Wem welcher State gehört, steht in `tools/world_gen/world.csv`; eine neue Nation ist dort eine Zeile. Von Hand ändert man die Dateien nicht. Nach einem HoI4-Patch neu erzeugen.

Paradis (alle Dateien unter `map/`, die States 543 und ab 1082, die Ortsnamen und `docs/PARADIS_MAP.md`) erzeugt `python tools/paradis_map/export.py "<HoI4-Installationsordner>"` aus `tools/paradis_map/layout.toml`. Nach einem HoI4-Patch neu erzeugen, danach `python tools/paradis_map/validate.py --game "<HoI4-Installationsordner>"`. `map/adjacencies.csv` bleibt vanilla, weil sie nichts vor der Insel nennt. Der Export bricht ab, falls ein Patch das ändert.

Achtung: Küstenprovinzen nie in einen anderen State verschieben, ohne `map/buildings.txt` anzupassen. Das Spiel stürzt sonst beim Laden ab (getestet in #8).

Die beiden Tech-Dateien schreibt `python tools/lock_techs.py "<HoI4-Installationsordner>"` aus den vanilla-Dateien. Nach einem HoI4-Patch neu ausführen.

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

Marley sieht als Besitzer der ganzen Welt noch die Ölfelder in Burma (`JAP.txt`) und mit Trial of Allegiance Guaporé (`BRA.txt`). Beides kann es nicht auslösen: Die Ölfelder brauchen einen Krieg mit einem Nachbarn, Guaporé einen Fokus Brasiliens, und Marley hat keine politische Macht (#10). Die Dateien enthalten viele andere Entscheidungen und bleiben deshalb unberührt.

### Events, on_actions und KI (#7)

| Bereich | Bleibt | Weg |
|---|---|---|
| Events | alle Dateien. Generische Events (Ideologie, Stabilität, Wahlen, Kapitulation, Kriegsgründe) können erscheinen | Länder-Events, über ihre Tags. Zwei News-Events ohne Länderbindung sperrt `aot_silence_vanilla_content` |
| on_actions | `00_on_actions.txt` (Generisches), `05_lar` (Agenten), `07_nsb` (Generals-Eigenschaften durch Armee-Ideen) | die Dateien aller anderen DLCs. Darin steckt fast nur Länder-Inhalt. Verloren geht auch die Generals-Eigenschaft für Exilregierungen |
| KI-Strategien | `default.txt`, `doctrines.txt`, `generic_operation_strats.txt`, `operatives_default.txt` | alle Länderdateien und alle Pläne |

Auf on_actions und KI-Strategien verweist keine andere vanilla-Datei, deshalb darf man sie leeren. Die leeren Dateien schreibt `python tools/stub_vanilla.py "<HoI4-Ordner>"`. Nach jedem HoI4-Patch erneut ausführen. Neue Events prüft `python tools/vanilla_reachable.py "<HoI4-Ordner>" events`.

## Marley als Kulisse (#10)

Alle Sperren stehen im Nationalgeist `aot_frozen_world_idea` (`common/ideas/aot_marley_ideas.txt`), das Verhalten der KI in `common/ai_strategy/aot_marley.txt`. Die KI-Datei wirkt nur, solange der Geist aktiv ist. Wer Marley später öffnet (MVP-46), entfernt den Geist und gibt Forschungsplätze. Den leeren Fokusbaum in `common/national_focus/aot_marley_focus.txt` ersetzt MVP-49.
