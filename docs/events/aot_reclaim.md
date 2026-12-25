# Gescheiterte Rückeroberung von Wall Maria

- **Issue:** #26
- **Namespace:** `aot_reclaim`
- **Zeitraum im Spiel:** Februar bis April 1937 (Anzeige 846), spätestens Ende Juli
- **Status:** umgesetzt, im Spiel ungetestet, vom Maintainer noch **nicht** gelesen

## Zweck

Das Getreide reicht nicht für alle hinter Wall Rose. Offiziell will die Krone Wall Maria zurückholen, in Wahrheit braucht sie weniger Esser. Der Spieler entscheidet, wie viele gehen. Gewinnen kann er nicht.

## Ablauf

1. `aot_reclaim.1` am 20. Februar 1937: Die Speicher sind leer, der Geist „Famine“ beginnt auf der schlimmsten Stufe. Der Spieler wählt, wer marschiert.
2. 14 Tage später prüft `aot_reclaim.10` (unsichtbar), ob gerade eine Welle angreift oder Titanen den Distrikt Trost besetzt halten. Falls ja, prüft es alle 7 Tage neu, ab dem 1. Juli 1937 wartet es nicht mehr.
3. `aot_reclaim.2`, frühestens am 6. März: Das Tor von Trost öffnet sich. Der Spieler kann Gewehre mitgeben.
4. 21 Tage später `aot_reclaim.3`: Die Operation ist gescheitert. Einwohner und Flüchtlinge sinken, die Hungersnot lässt je nach Wahl nach.

Ohne Welle endet die Kette am 27. März. Kommt Welle 3 so spät wie möglich (#24), endet sie Anfang Mai, nach einem Durchbruch in Trost spätestens Ende Juli. Bis zur Schlacht um Trost im November (#28) ist sie immer vorbei.

Ist Wall Maria nicht gefallen oder Wall Rose schon verloren (beides nur per Debug), kommt die Kette nicht oder bricht ab.

## Event `aot_reclaim.1`

- **Art:** country_event, sichtbar
- **Empfänger:** PDS
- **Auslöser:** `on_startup` über `aot_schedule_reclaim`, 415 Tage
- **Bedingungen:** `aot_maria_fallen`, nicht `aot_rose_fallen`, Kette lief noch nicht (`aot_reclaim_started`)
- **Sofort-Effekte:** Hungersnot auf Stufe 1 (schlimmste)
- **Bild:** `GFX_report_event_generic_read_write` (Platzhalter)

| Option | Es gehen | Effekte sofort | Hungersnot danach | KI-Gewicht |
|---|---|---|---|---|
| a: Jeder, der laufen kann | 250.000 | Stabilität -4 %, Flag `aot_reclaim_everyone` | zwei Stufen besser | 50 |
| b: Nur Freiwillige | 125.000 | Stabilität -2 %, Flag `aot_reclaim_volunteers` | eine Stufe besser | 35 |
| c: Nur so viele, wie das Survey Corps schützen kann | 45.000 | politische Macht -50, Flag `aot_reclaim_few` | unverändert | 15 |

Alle Optionen lösen `aot_reclaim.10` nach 14 Tagen aus.

## Event `aot_reclaim.2`

- **Art:** country_event, sichtbar
- **Empfänger:** PDS
- **Auslöser:** `aot_reclaim.10`
- **Bedingungen:** Wall Rose steht, noch nicht aufgebrochen (`aot_reclaim_departed`)
- **Sofort-Effekte:** Event 3 nach 21 Tagen
- **Bild:** `GFX_report_event_generic_train` (Platzhalter)

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Gewehre mitgeben (nur mit 2.000 Gewehren im Lager) | 2.000 Gewehre weniger, ein Sechstel bis ein Fünftel weniger Tote, Flag `aot_reclaim_armed` | 50 |
| b: Die Gewehre bleiben auf der Mauer | keine | 50 |

## Event `aot_reclaim.3`

- **Art:** country_event, sichtbar, Text je nach Wahl in Event 1
- **Empfänger:** PDS
- **Auslöser:** Event 2
- **Bedingungen:** Wall Rose steht, noch nicht gescheitert (`aot_reclaim_failed`)
- **Sofort-Effekte:** Tote nach der Tabelle unten, Hungersnot nach der Wahl, Flag `aot_reclaim_failed`
- **Bild:** `GFX_report_event_generic_army` (Platzhalter)

| Wahl | Tote ohne Gewehre | Tote mit Gewehren |
|---|---|---|
| a: Jeder | 240.000 | 200.000 |
| b: Freiwillige | 120.000 | 100.000 |
| c: Wenige | 40.000 | 32.000 |

Die Toten kommen zu gleichen Teilen aus den States 1099–1102. `aot_refugees` sinkt um dieselbe Zahl, aber nicht unter 0.

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Lest jeden Namen vor | Stabilität -3 %, Kriegsunterstützung +5 %, 5 Einfluss vom Adel zum Survey Corps, Flag `aot_reclaim_names_read` | 50 |
| b: Sie starben als Helden | Stabilität +3 %, 5 Einfluss vom Survey Corps zum Adel, Flag `aot_reclaim_called_heroes` | 50 |

Die Texte stehen in `localisation/*/aot_reclaim_l_*.yml`.

## Hungersnot

Ein Nationalgeist mit drei Stufen (`common/ideas/aot_famine_ideas.txt`), Stufe 1 ist die schlimmste. Keine Kampfwerte, weil die Wellen auf die Grundwerte gerechnet sind.

| Stufe | Stabilität | Fabrikleistung | Bevölkerungswachstum |
|---|---|---|---|
| 1 | -6 % | -9 % | -60 % |
| 2 | -4 % | -6 % | -40 % |
| 3 | -2 % | -3 % | -20 % |

Für andere Features, im Scope PDS:

- `aot_lower_famine`: eine Stufe besser, nach Stufe 3 ist der Geist weg.
- `aot_raise_famine`: eine Stufe schlimmer, ohne Geist beginnt sie bei Stufe 3.

Diese Kette beendet die Hungersnot nie ganz. **Das Ende muss #27 liefern**, zum Beispiel über „Aid the Refugees“.

## Rechnung

Manpower: Jeder Tote kostet Rekruten nach dem Wehrpflichtsatz, mit dem ersten Fokus 3,5 % (2,5 % + 1 %).

| Wahl | Verlorene Rekruten |
|---|---|
| a | 7.000 bis 8.400 |
| b | 3.500 bis 4.200 |
| c | 1.120 bis 1.400 |

Mit dem ersten Fokus sind vorher rechnerisch mindestens etwa 30.000 frei, solange der Spieler keine Divisionen ausbildet.

Stabilität: Im schlechtesten Weg durch beide Ketten bleiben gut 20 %, ohne die Boni der Fokusse.

## Flags und Variablen

| Name | Gelesen / geschrieben | Wirkung |
|---|---|---|
| `aot_reclaim_everyone`, `aot_reclaim_volunteers`, `aot_reclaim_few` | geschrieben | Genau eines davon, wer ging |
| `aot_reclaim_armed` | geschrieben | Gewehre mitgegeben |
| `aot_reclaim_failed` | geschrieben | Die Operation ist vorbei |
| `aot_reclaim_names_read`, `aot_reclaim_called_heroes` | geschrieben | Genau eines davon, was danach erzählt wird |
| `aot_reclaim_dead` | geschrieben | Tote in Tausend, 32 bis 240 |
| `aot_reclaim_started`, `aot_reclaim_departed` | intern | Event 1 und 2 liefen schon |
| `aot_refugees` | geschrieben | sinkt um die Toten |
| `aot_maria_fallen`, `aot_rose_fallen`, `aot_titan_wave_*`, Kontrolle über 1091 | gelesen | siehe oben |
| `aot_inf_*` | geschrieben | Summe bleibt unverändert |

## DLC

Kein DLC.

## Spieltest

`event aot_debug.61`, erst nach dem Fall von Wall Maria:

1. „Start the chain again“, eine Option wählen, dann „Open the gate now“ und „Report the failure now“ statt zu warten.
2. Für jede Option von Event 1 wiederholen. Tote, Flüchtlinge und die Stufe der Hungersnot mit den Tabellen vergleichen.
3. Einmal ohne Debug bis Mai 1937 laufen lassen und die Termine prüfen.

Nach einem Neustart per Debug kommen die alten, schon geplanten Events noch an und können die neue Kette vorziehen.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Die Zahl der Toten ist kleiner als im Kanon (knapp 20 % der Bevölkerung, siehe `docs/lore.md`), weil sie die Zahl der Flüchtlinge nicht übersteigen darf: höchstens etwa 7 %.
- Startet eine Welle erst nach dem Aufbruch (Welle 4 kann ab Mitte März angekündigt werden), laufen beide nebeneinander. Das stört nur im Text.
