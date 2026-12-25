# Paradis: States und Provinzen

Erzeugt von `tools/paradis_map/export.py`, nicht von Hand ändern. State-IDs stehen fest in `tools/paradis_map/layout.toml`. Provinz-IDs können sich ändern, wenn sich dort Zonen oder Mauern ändern. Mauern sind unpassierbar.

## States

| ID | Key | Name | Besitzer | Provinzen |
|---|---|---|---|---|
| 543 | `mitras` | Mitras | PDS | 7 |
| 1082 | `wall_maria` | Wall Maria | PDS | 8 |
| 1083 | `wall_rose` | Wall Rose | PDS | 8 |
| 1084 | `wall_sina` | Wall Sina | PDS | 8 |
| 1085 | `orvud` | Orvud District | PDS | 2 |
| 1086 | `stohess` | Stohess District | PDS | 2 |
| 1087 | `ehrmich` | Ehrmich District | PDS | 2 |
| 1088 | `yarckel` | Yarckel District | PDS | 2 |
| 1089 | `utopia` | Utopia District | PDS | 2 |
| 1090 | `karanes` | Karanes District | PDS | 2 |
| 1091 | `trost` | Trost District | PDS | 2 |
| 1092 | `krolva` | Krolva District | PDS | 2 |
| 1093 | `nedlay` | Nedlay District | PDS | 2 |
| 1094 | `holst` | Holst District | PDS | 2 |
| 1095 | `shiganshina` | Shiganshina District | PDS | 2 |
| 1096 | `quinta` | Quinta District | PDS | 2 |
| 1097 | `sina_north` | Northern Sina | PDS | 14 |
| 1098 | `sina_south` | Southern Sina | PDS | 14 |
| 1099 | `rose_north` | Northern Rose | PDS | 26 |
| 1100 | `rose_east` | Eastern Rose | PDS | 14 |
| 1101 | `rose_south` | Southern Rose | PDS | 19 |
| 1102 | `rose_west` | Western Rose | PDS | 12 |
| 1103 | `maria_north` | Northern Maria | PDS | 27 |
| 1104 | `maria_east` | Eastern Maria | PDS | 21 |
| 1105 | `maria_south` | Southern Maria | PDS | 25 |
| 1106 | `maria_west` | Western Maria | PDS | 22 |
| 1107 | `outside_peninsula` | Northern Peninsula | TTN | 19 |
| 1108 | `outside_north` | Northern Wilds | TTN | 44 |
| 1109 | `outside_east` | Eastern Wilds | TTN | 14 |
| 1110 | `outside_south` | Southern Wilds | TTN | 26 |
| 1111 | `outside_west` | Western Wilds | TTN | 13 |

## Districts

Die Stadt trägt die Siegpunkte, das Tor davor die Festung.

| Key | Mauer | State | Stadt | Tor | Innen | Außen |
|---|---|---|---|---|---|---|
| `orvud` | sina | 1085 | 13720 | 13721 | 1097 | 1099 |
| `stohess` | sina | 1086 | 13722 | 13723 | 1097, 1098 | 1100 |
| `ehrmich` | sina | 1087 | 13724 | 13725 | 1098 | 1101 |
| `yarckel` | sina | 1088 | 13726 | 13727 | 1097, 1098 | 1102 |
| `utopia` | rose | 1089 | 13736 | 13737 | 1099 | 1103 |
| `karanes` | rose | 1090 | 13738 | 13739 | 1100 | 1104 |
| `trost` | rose | 1091 | 13740 | 13741 | 1101 | 1105 |
| `krolva` | rose | 1092 | 13742 | 13743 | 1102 | 1106 |
| `nedlay` | maria | 1093 | 13752 | 13753 | 1103 | 1108 |
| `holst` | maria | 1094 | 13754 | 13755 | 1104 | 1109 |
| `shiganshina` | maria | 1095 | 13756 | 13757 | 1105 | 1110 |
| `quinta` | maria | 1096 | 13758 | 13759 | 1106 | 1111 |

„Innen“ und „Außen“ sind die States, die an Stadt und Tor grenzen.

## Landmarks

| Key | Provinz | State | Siegpunkte |
|---|---|---|---|
| `mitras` | 5128 | 543 | 30 |
| `underground_city` | 2200 | 543 | 3 |
| `reiss_chapel` | 13440 | 1099 | 3 |
| `utgard_castle` | 13441 | 1102 | 1 |
| `ragako` | 13442 | 1101 | 1 |
| `dauper` | 13443 | 1102 | 1 |
| `old_survey_corps_hq` | 13444 | 1101 | 1 |
| `training_grounds` | 13445 | 1101 | 1 |
| `industrial_city` | 13446 | 1101 | 1 |
| `giant_forest_southeast` | 13510 | 1104 | 1 |
| `giant_forest_southwest` | 13511 | 1105 | 1 |
| `giant_forest_south` | 13512 | 1105 | 1 |
| `southern_harbor` | 5222 | 1110 | 1 |
