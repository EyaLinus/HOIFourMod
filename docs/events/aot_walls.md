# Mauern

- **Issue:** #22
- **Namespace:** `aot_walls`
- **Zeitraum im Spiel:** ab Spielstart
- **Status:** umgesetzt, Balance ungetestet

## Zweck

Die Mauern sind die wichtigste Ressource von Paradis. Der Spieler hält ihre Integrität hoch, ein Durchbruch kostet einen ganzen Ring.

## Ablauf

1. Jede Mauer hat eine Integrität von 0 bis 100 (`aot_wall_maria`, `aot_wall_rose`, `aot_wall_sina`).
2. `on_monthly_PDS` gibt jeder stehenden Mauer 2 Punkte, ab `aot_inf_garrison` 40 sind es 4, unter 15 nur 1. Der Fokus „Masons of the Walls“ (`aot_pds_wall_masons`) legt 1 Punkt drauf.
3. Die Decision „Repair Wall …“ kostet 50 politische Macht und 5.000 Manpower und bringt nach 30 Tagen 15 Punkte. Je Mauer läuft eine zur gleichen Zeit.
4. Maria fällt bei 0. Rose und Sina bleiben bei 0 stehen, bis `aot_basement_reached` gesetzt ist.
5. Drei Tage nach einem Durchbruch erscheint `aot_walls.1` (Flüchtlinge).

## Effekte für andere Features

Alle laufen im Scope PDS. In sichtbaren Event-Optionen in `hidden_effect` setzen, sonst listet der Tooltip jeden State auf.

```
# Schaden, zum Beispiel nach einer Welle (#24)
set_temp_variable = { aot_wall_damage = 15 }
aot_damage_wall_rose = yes		# oder _maria, _sina

# Reparatur ohne Decision
set_temp_variable = { aot_wall_repair = 10 }
aot_repair_wall_rose = yes		# oder _maria, _sina

# Durchbruch durch die Story (#23)
aot_breach_wall_maria = yes		# oder _rose, _sina
```

Ein Durchbruch wirkt sofort und nur einmal je Mauer:

- Das Südtor der Mauer verliert seine Festung: Shiganshina, Trost oder Ehrmich.
- Alle Divisionen von Paradis im Ring stehen danach im nächsten inneren Ring, Divisionen der Titanen bleiben. Wer den Truppen Zeit geben will, löst den Durchbruch später aus.
- Die Hälfte der Einwohner zieht mit, `aot_refugees` steigt um dieselbe Zahl in Tausend. Bei Maria ändert die Story die Zahl danach um +60 oder -100, siehe `aot_shiganshina.md`.
- Der Ring samt seinen vier Districts geht an TTN. Paradis behält die Cores, TTN bekommt eigene: Auf offenem Land verteidigen sich Titanen doppelt so stark (`army_core_defence_factor`). Wer einen Ring zurückgibt (MVP-41), entfernt den Core von TTN wieder. Der Mauer-State folgt von selbst über `force_link_ownership_to`.
- Bei Sina bleibt Mitras übrig.

| Mauer | Ring an TTN | Flüchtlinge | Ziel |
|---|---|---|---|
| Maria | 1093–1096, 1103–1106 | 400.000 | 1099–1102 |
| Rose | 1089–1092, 1099–1102 | 700.000 | 1097, 1098 |
| Sina | 1085–1088, 1097, 1098 | 510.000 | 543 |

Die Effekte erzeugen keine Titanen und erklären keinen Krieg. Stabilität und Manpower-Verluste gehören zu den Story-Events.

Soll nur ein Tor schwächer werden, ohne dass der Ring fällt (#24, #28), reicht `set_building_level` auf die Tor-Provinz aus `docs/PARADIS_MAP.md`:

```
1091 = {
	set_building_level = {
		type = bunker
		level = 2
		province = { id = 13741 }
	}
}
```

## Events

Texte stehen in `localisation/*/aot_walls_l_*.yml`.

| ID | Inhalt | Optionen |
|---|---|---|
| 1 | Flüchtlinge, Text je nach zuletzt gefallener Mauer | a: Bestätigung |

## DLC

Kein DLC. Widerstand in den verlorenen States ist für TTN abgeschaltet.

## Spieltest

`event aot_debug.30`: Integrität auf 50, Rose auf 0 (fällt nicht), Durchbruch Maria oder Rose. Verlorene Ringe kommen durch das Zurücksetzen in `aot_debug.1` nicht wieder.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Niedrige Integrität hat bei Rose und Sina vor dem Keller keine Folge. Wenn sich das im Spieltest leer anfühlt, wäre ein Malus unter 50 der nächste Schritt.
- Die Rückeroberung einer Mauer (Flag löschen, Integrität und Festung herstellen) folgt mit MVP-41.
- Folgen der Flüchtlinge: `docs/events/aot_refugees.md`.
