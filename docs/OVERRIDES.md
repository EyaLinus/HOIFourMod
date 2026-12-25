# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `history/countries/` (ganzer Ordner, `replace_path`) | Vanilla-Länder sollen keine Armeen, Regierungen und Figuren mitbringen (#8) | 1.20.2.1 |
| `common/bookmarks/` (ganzer Ordner, `replace_path`) | Nur Paradis soll zur Wahl stehen (#8) | 1.20.2.1 |
| `history/states/` (ganzer Ordner, `replace_path`) | Marley besitzt die ganze Welt außer Paradis; reale Kernländer, Ansprüche und datierte Besitzwechsel entfallen (#9) | 1.20.2.1 |
| `map/provinces.bmp`, `map/definition.csv` | Madagaskar ist auf rund das Fünffache der Fläche vergrößert und in 365 Provinzen geteilt, 69 Seeprovinzen davor sind verschoben (#14) | 1.20.2.1 |
| `map/unitstacks.txt`, `map/buildings.txt` | Positionen für die neuen Provinzen und States, ohne sie stürzt das Spiel ab (#14) | 1.20.2.1 |
| `map/supply_nodes.txt`, `map/railways.txt` | 5 Versorgungsknoten und 4 Strecken auf Paradis angehängt, der Rest ist vanilla (#14) | 1.20.2.1 |
| `map/heightmap.bmp`, `map/terrain.bmp`, `map/rivers.bmp`, `map/trees.bmp`, `map/world_normal.bmp`, `map/terrain/colormap_rgb_cityemissivemask_a.dds` | Höhen, Texturen, Flüsse, Bäume und Farben der vergrößerten Insel; außerhalb der Insel gleicht jedes Pixel vanilla, das prüft der Export (#15). `map/cities.bmp` bleibt vanilla | 1.20.2.1 |
| `map/strategicregions/181-Madgascar.txt` | Neue Provinzen der Insel (#14) | 1.20.2.1 |
| Loc-Schlüssel in `localisation/*/replace/aot_paradis_map_l_*.yml` | Orte mit alter Provinz-ID und die Strategic Region sollen nicht nach Madagaskar heißen (#14) | 1.20.2.1 |

Die Dateien `history/countries/* - vanilla stub.txt` enthalten nur die Hauptstadt. Ohne sie stürzt das Spiel beim Laden ab, weil `replace_path` alle vanilla-Länder leert (getestet in #8). Nach einem HoI4-Patch neu erzeugen: `python tools/build_country_stubs.py "<HoI4-Installationsordner>"`.

Die übrigen State-Dateien erzeugt `python tools/world_gen/build_world.py "<HoI4-Installationsordner>"`. Wem welcher State gehört, steht in `tools/world_gen/world.csv`; eine neue Nation ist dort eine Zeile. Von Hand ändert man die Dateien nicht. Nach einem HoI4-Patch neu erzeugen.

Paradis (alle Dateien unter `map/`, die States 543 und ab 1082, die Ortsnamen und `docs/PARADIS_MAP.md`) erzeugt `python tools/paradis_map/export.py "<HoI4-Installationsordner>"` aus `tools/paradis_map/layout.toml`. Nach einem HoI4-Patch neu erzeugen, danach `python tools/paradis_map/validate.py --game "<HoI4-Installationsordner>"`. `map/adjacencies.csv` bleibt vanilla, weil sie nichts vor der Insel nennt. Der Export bricht ab, falls ein Patch das ändert.

Achtung: Küstenprovinzen nie in einen anderen State verschieben, ohne `map/buildings.txt` anzupassen. Das Spiel stürzt sonst beim Laden ab (getestet in #8).
