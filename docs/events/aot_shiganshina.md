# Fall von Shiganshina

- **Issue:** #23
- **Namespace:** `aot_shiganshina`
- **Zeitraum im Spiel:** Januar 1936 (Anzeige 845)
- **Status:** umgesetzt, im Spiel ungetestet, vom Maintainer noch **nicht** gelesen

## Zweck

Das Spiel beginnt mit dem Verlust. Der Spieler kann Wall Maria nicht retten, er entscheidet nur, wofür er die letzten Tage nutzt und welche Geschichte Mitras danach erzählt.

## Ablauf

1. `aot_shiganshina.1` am 3. Januar 1936: Das äußere Tor von Shiganshina ist zerstört, die Festung am Tor fällt auf 0. Das Land bleibt vorerst bei Paradis.
2. Je nach Option hält das innere Tor noch 4, 7 oder 10 Tage. Das ist die Zeit für den Rückzug.
3. `aot_shiganshina.2`: Das innere Tor fällt, `aot_breach_wall_maria` läuft. Wer noch im Ring steht, wird nach Wall Rose versetzt.
4. Drei Tage später erscheint `aot_walls.1` (Flüchtlinge, #22).
5. Sieben Tage nach dem Fall: `aot_shiganshina.3`, die Bekanntmachung aus Mitras. Damit endet die Kette, spätestens am 20. Januar.

Ist Wall Maria schon auf anderem Weg gefallen (nur per Debug), kommen 1 und 2 nicht mehr.

## Rückzug

Zum Start steht keine Division in Wall Maria. Die Kette erzeugt dort auch keine: Die Wellen (#24) sind auf zehn Divisionen gerechnet. Die Frist gilt für alles, was der Spieler selbst nach Maria schickt. Die Titanen greifen in dieser Zeit nicht an, und der Durchbruch vernichtet keine Division.

## Event `aot_shiganshina.1`

- **Art:** country_event, sichtbar
- **Empfänger:** PDS
- **Auslöser:** `on_startup` über `aot_schedule_shiganshina`, 2 Tage
- **Bedingungen:** Maria steht, Kette lief noch nicht (`aot_shiganshina_attacked`)
- **Sofort-Effekte:** Festung in Provinz 13757 auf 0
- **Bild:** `GFX_report_event_generic_riot` (Platzhalter)

| Option | Effekte | Folge-Event | KI-Gewicht |
|---|---|---|---|
| a: Zuerst die Menschen | Stabilität -5 %, 60.000 Flüchtlinge mehr, Flag `aot_fall_people_first` | .2 nach 7 Tagen | 60 |
| b: Das innere Tor halten | Manpower -2.000, Stabilität -3 %, Kriegsunterstützung +5 %, Flag `aot_fall_gate_held` | .2 nach 10 Tagen | 30 |
| c: Wall Rose sofort schließen | Stabilität -8 %, politische Macht +50, 100.000 Flüchtlinge weniger, Flag `aot_fall_rose_sealed` | .2 nach 4 Tagen | 10 |

## Event `aot_shiganshina.2`

- **Art:** country_event, sichtbar
- **Empfänger:** PDS
- **Auslöser:** Event 1
- **Bedingungen:** Maria steht noch
- **Sofort-Effekte:** `aot_breach_wall_maria`, danach die Flüchtlinge nach der Wahl aus Event 1, Event 3 nach 7 Tagen
- **Bild:** `GFX_report_event_generic_army` (Platzhalter)

| Option | Effekte | Folge-Event | KI-Gewicht |
|---|---|---|---|
| a: Jeder, der ein Gewehr halten kann | Manpower +18.000, Stabilität -8 % | .3 | 50 |
| b: Nur Freiwillige | Manpower +12.000, Stabilität -5 % | .3 | 50 |

## Event `aot_shiganshina.3`

- **Art:** country_event, sichtbar
- **Empfänger:** PDS
- **Auslöser:** Event 2
- **Bedingungen:** keine
- **Sofort-Effekte:** keine
- **Bild:** `GFX_report_event_generic_conference` (Platzhalter)

| Option | Effekte | Folge-Event | KI-Gewicht |
|---|---|---|---|
| a: Die Wahrheit | Stabilität -3 %, Kriegsunterstützung +10 %, 5 Einfluss vom Adel zum Survey Corps, Flag `aot_fall_truth_told` | – | 40 |
| b: Die Garrison ist schuld | Stabilität +2 %, 5 Einfluss von der Garrison zur Military Police, Flag `aot_fall_garrison_blamed` | – | 30 |
| c: Schweigen | Stabilität +5 %, Kriegsunterstützung -5 %, Flag `aot_fall_silenced` | – | 30 |

Die Texte stehen in `localisation/*/aot_shiganshina_l_*.yml`.

## Rechnung

Manpower: 3,72 Mio. Einwohner × 2,5 % = 93.000, davon 88.000 in den zehn Divisionen. Nach dem Fall fehlen 400.000 Einwohner, also 10.000 Rekruten, und der Vorrat läge bei -5.000. Deshalb bringen beide Optionen in Event 2 Manpower.

| Weg | Frei nach der Kette |
|---|---|
| Schlechtester: Rose geschlossen, nur Freiwillige | ca. 4.500 |
| Bester: Menschen zuerst, jeder mit Gewehr | ca. 14.500 |

Der erste Fokus aus #25 bringt nach 35 Tagen etwa 33.000 dazu. Die Rechnung hier deckt die Wochen davor.

Stabilität: Start 50 %, danach je nach Wahl 31 bis 47 %.

## Flags und Variablen

| Name | Gelesen / geschrieben | Wirkung |
|---|---|---|
| `aot_fall_people_first`, `aot_fall_gate_held`, `aot_fall_rose_sealed` | geschrieben | Genau eines davon, für spätere Pfade |
| `aot_fall_truth_told`, `aot_fall_garrison_blamed`, `aot_fall_silenced` | geschrieben | Genau eines davon, für spätere Pfade |
| `aot_shiganshina_attacked` | intern | Kette lief schon |
| `aot_maria_fallen` | gelesen, über den Durchbruch geschrieben | siehe `docs/events/aot_walls.md` |
| `aot_refugees` | geschrieben | +60 oder -100 (Tausend), dieselbe Zahl geht in die States 1099–1102 |
| `aot_inf_*` | geschrieben | Summe bleibt 100 |

## DLC

Kein DLC.

## Spieltest

1. Neues Spiel als Paradis, 30 Tage laufen lassen. Am 3. Januar kommt Event 1, am Ende steht die Front an Wall Rose.
2. Vorher eine Division nach Shiganshina schicken und stehen lassen: Nach Event 2 steht sie in Southern Rose.
3. `event aot_debug.60` startet die Kette neu oder springt zu Event 2 (beides nur, solange Maria steht) oder zu Event 3.
4. Manpower und Stabilität mit der Rechnung oben vergleichen.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Unsicher: ob `add_manpower` einen rechnerisch negativen Vorrat voll ausgleicht oder erst ab 0 zählt. Im zweiten Fall bleibt mehr übrig als berechnet.
- Shiganshina bleibt auf der Karte bis Event 2 bei Paradis, obwohl der Text den Distrikt schon als überrannt beschreibt. Den State früher zu übergeben, hätte Titanen-Divisionen im Distrikt zurückgelassen, wenn der Rest nach Wall Rose vorrückt.
