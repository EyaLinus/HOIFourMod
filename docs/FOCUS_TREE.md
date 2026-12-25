# Fokusbaum Paradis

Datei: `common/national_focus/aot_paradis_focus.txt`, Baum `aot_pds_focus_tree`. IDs beginnen mit `aot_pds_`. Alle Äste liegen in diesem einen Baum.

## Layout

Eine Spalte (x) ist 96 Pixel breit, eine Reihe (y) 130 Pixel hoch. Nebeneinander liegende Fokusse brauchen zwei Spalten Abstand.

| Ast | Issue | x | y | Hängt an |
|---|---|---|---|---|
| Survey Corps | MVP-35 | 0–8 | 0–6 | eigene Wurzel bei x 4, y 0, läuft parallel zu „Defense“ |
| Defense | #25 | 10–18 | 0–4 | Wurzel `aot_pds_hold_wall_rose` bei x 14, y 0 |
| The Basement | MVP-41 | 14 | 5 | `aot_pds_walls_still_stand` |
| Reclamation and Unification | MVP-42 | 10–18 | 6–9 | „The Basement“ |
| Crown and Nobility | MVP-40 | 20–28 | 0–5 | eigene Wurzel bei x 24, y 0, per Flag aus der Story frei |
| The Truth | MVP-47 | 10–18 | 10–14 | letzter Fokus von „Reclamation and Unification“ |

Die Dauerfokusse stehen links unter „Survey Corps“ (Pixel 50 / 1100). Positionen im Ast „Defense“ sind relativ zu seiner Wurzel, mit ihr wandert der ganze Ast.

### Andockpunkte für alternative Pfade

- **Nach dem Putsch:** Der letzte Fokus von „Crown and Nobility“ ist die Verzweigung. Alternative Pfade beginnen bei x 20–28 ab y 6 und schließen sich mit `mutually_exclusive` aus.
- **Nach „The Basement“:** Statt „Reclamation and Unification“ kann hier ein zweiter Pfad bei x 20–28 ab y 10 abzweigen.
- **Nicht im Ast „Defense“ andocken.** Er ist Pflicht für alle Pfade, die Wellen sind auf ihn gerechnet.

## Ast „Defense“

| Fokus | Tage | Voraussetzung | Start-Mali | Dazu |
|---|---|---|---|---|
| Hold Wall Rose | 35 | – | Hundred Years | Geist „Call to the Walls“: rekrutierbare Bevölkerung +1 % |
| Masons of the Walls | 84 | Hold Wall Rose | Idle Workshops | jede stehende Mauer +10 Integrität, Pflege +1 im Monat |
| No More Card Games | 84 | Hold Wall Rose | Neglected Regiments | 15 Heereserfahrung |
| Open the Storehouses | 84 | Hold Wall Rose | Hundred Years | Stabilität +5 % |
| Cannon Foundries | 84 | Masons of the Walls | Idle Workshops | 1 Militärfabrik in Southern Rose |
| A Third ODM Division | 84 | No More Card Games | Neglected Regiments | 1 ODM-Division hinter Trost |
| Work for the Displaced | 84 | Open the Storehouses | Idle Workshops | 1 zivile Fabrik in Eastern Rose, „Call to the Walls“ steigt auf +1,5 % |
| Gate Arsenals | 84 | Cannon Foundries und A Third ODM Division | Neglected Regiments | 15 Heereserfahrung, 72 Cannons |
| The Walls Still Stand | 84 | Gate Arsenals und Work for the Displaced | Hundred Years | Stabilität +5 %, Kriegsunterstützung +5 %, 100 politische Macht |

Regeln, die `tools/tests/test_focus.py` prüft:

- Zusammen 707 Tage, ohne Pause fertig am 8. Dezember 1937.
- Die ODM-Division ist in jeder Reihenfolge spätestens der siebte Fokus, ohne Pause also spätestens nach 539 Tagen (Ende Juni 1937). Bis Welle 5 am 1. August bleiben gut fünf Wochen Luft.
- Jeder Malus verschwindet genau mit dem letzten seiner drei Fokusse.
- Kein Fokus hat `available`. Gehört das Ziel einer Belohnung nicht mehr Paradis, geht sie nach Mitras.

Bewusst keine Kampfwerte und keine höheren Festungen: Die Wellen sind auf Festung 4 und die Grundwerte der Divisionen gerechnet. Alle Zahlen sind Startwerte und im Spiel ungetestet.
