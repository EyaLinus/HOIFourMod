# Schlacht um Trost

- **Issue:** #28
- **Namespace:** `aot_trost`
- **Zeitraum im Spiel:** November 1937 bis Januar 1938 (Anzeige 846 bis 847)
- **Status:** umgesetzt, im Spiel ungetestet, vom Maintainer noch **nicht** gelesen

## Zweck

Der Höhepunkt der ersten zwei Jahre. Wie in Shiganshina bricht der Colossus Titan ein Tor auf, aber diesmal kann der Spieler es halten. Danach zieht ein Abschluss-Event Bilanz, und das Spiel läuft frei weiter.

## Ablauf

1. Der Abschluss des 104. Jahrgangs am 1. Oktober 1937 (`aot_cadets.2`) startet die Kette über `aot_schedule_trost`.
2. Ab dem 2. November prüft `aot_trost.90` (unsichtbar) alle 7 Tage, ob Trost beginnen darf.
3. `aot_trost.1`: Warnung. Welle 6 sammelt sich vor Trost.
4. 14 Tage später `aot_trost.2`: Das Tor bricht, die Festung sinkt von 4 auf 2. Die Mission „Hold Trost“ läuft 30 Tage, die Welle greift an.
5. 7 Tage danach `aot_trost.3`: In der Stadt kämpft ein Titan gegen Titanen. Der Spieler entscheidet, was mit dem Kadetten geschieht.
6. Ausgang:
   - **Gehalten** (`aot_trost.4`), wenn die Mission abläuft, ohne dass die Stadt gefallen ist. Das Tor wird versiegelt, die Festung steht wieder auf 4.
   - **Verloren** (`aot_trost.5`), sobald die Titanen die Stadt (Provinz 13740) kontrollieren. Die Welle endet, Wall Rose hält.
7. Nur nach einer Niederlage: Erobert Paradis beide Provinzen des Districts zurück, kommt `aot_trost.6` und die Festung steht wieder auf 4. Sonst ziehen die Titanen nach 119 Tagen ab, und die Festung bleibt auf 2.
8. 14 Tage nach dem Ausgang `aot_trost.7`: Bilanz der zwei Jahre.

### Wann es losgeht

| Fall | Warnung | Tor bricht |
|---|---|---|
| Nach Plan | 2. November 1937 | 16. November |
| Welle 5 kam spät | bis 7. Dezember | bis 21. Dezember |
| Durchbruch in Welle 5 oder Sicherheitsnetz aktiv | 7. Dezember | 21. Dezember |

Bis zum 1. Dezember gilt `aot_titan_wave_possible` (Abstand, Pause nach Durchbruch, Sicherheitsnetz) und `aot_reclaim_failed`. Danach beginnt Trost bei der nächsten Prüfung auch ohne diese Bedingungen. Auf eine laufende Welle wartet die Kette immer. Halten Titanen dann noch den District Trost, räumt ihn die Warnung vorher.

Nach dem spätesten Durchbruch in Welle 5 bleiben so noch rund 67 statt 90 Tage bis zum Angriff. Das ist der Preis dafür, dass das Finale im Dezember kommt.

## Welle 6

- Angreifer aus #24: 2 Heavy Packs, 2 Charging Hordes, 1 Abnormal Pack.
- Gerechnet hält das Tor mit 2 Garrison-Divisionen mit Cannons und 2 ODM-Divisionen. Die Warnung nennt das dem Spieler.
- Das Sicherheitsnetz (Armee unter 45.000 Mann, Wall Rose unter 20) beendet Trost **nicht**. Es würde sonst einen Sieg verschenken. Verloren gehen kann höchstens der District.
- Der Ablauf der Mission entscheidet. Fällt sie aus, beendet die Wellenprüfung den Angriff nach 33 Tagen.

## Events

Alle sichtbaren Events sind country_events für PDS und werden nur aufgerufen. Bilder sind vanilla-Platzhalter. Texte stehen in `localisation/*/aot_trost_l_*.yml`.

### `aot_trost.1` Warnung

Eine Option zur Bestätigung.

### `aot_trost.2` Das Tor bricht

Sofort: Festung in 13741 auf 2, Mission `aot_hold_trost`, Event 3 nach 7 Tagen.

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Die Kadetten kämpfen mit | 3.000 Manpower, Stabilität -2 % | 50 |
| b: Die Kadetten bringen die Leute hinaus | politische Macht -25, Flag `aot_trost_evacuated`: bei einer Niederlage 10.000 Tote weniger | 50 |

### `aot_trost.3` Ein Titan, der Titanen tötet

Kommt nur, solange die Schlacht läuft.

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Pixis vertrauen | Stabilität -2 %, Kriegsunterstützung +5 %, Flag `aot_trost_cadet_trusted` | 60 |
| b: In Ketten legen | Stabilität +3 %, 5 Einfluss vom Survey Corps zum Adel, Flag `aot_trost_cadet_chained` | 40 |

Die Wahl ändert den Text des Sieges, nicht den Kampf. Der Titan ist keine Einheit und keine Mechanik.

### `aot_trost.4` Trost hält

Sofort: Festung 4, Flag `aot_trost_held`, Event 7 nach 14 Tagen. Der Druck in Trost sinkt um 35 wie bei jeder abgewehrten Welle. Text je nach Wahl in Event 3.

Beide Optionen: Stabilität +8 %, Kriegsunterstützung +10 %, 100 politische Macht, 25 Heereserfahrung. Dazu 5 Einfluss vom Adel an das Survey Corps (a) oder an die Garrison (b).

### `aot_trost.5` Trost ist verloren

Sofort: Flag `aot_trost_lost`, Wall Rose -25 Integrität, Event 7 nach 14 Tagen. 50.000 Menschen verlassen den State Trost. Davon erreichen 30.000 Southern Rose und zählen als Flüchtlinge (und essen mit, siehe `aot_refugees.md`), mit `aot_trost_evacuated` 40.000. Der Rest ist tot.

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Das innere Tor halten | Stabilität -4 % | 50 |
| b: Sofort zurückschlagen | Stabilität -6 %, Kriegsunterstützung +5 % | 50 |

Der Moment für einen Gegenangriff ist günstig: Das Wellenende nimmt den Titanen am Tor 95 % der Organisation.

### `aot_trost.6` Trost ist wieder frei

Der Text hängt davon ab, wie es dazu kam. Zurückerobert: Festung 4, Stabilität +5 %, Kriegsunterstützung +5 %, Flag `aot_trost_retaken`. Von selbst geräumt: keine Effekte, die Festung bleibt auf 2 und lässt sich normal ausbauen.

### `aot_trost.7` Zwei Jahre

Zählt Flüchtlinge, Tote der Rückeroberung, Wellen und den Zustand von Wall Rose auf. Drei Texte: gehalten, verloren, zurückerobert. Keine Effekte.

### Unsichtbar

| ID | Scope | Aufgabe |
|---|---|---|
| 90 | PDS | Wöchentliche Prüfung, ob Trost beginnt |
| 91 | PDS | Wöchentliche Prüfung nach einer Niederlage |

## Rechnung

- Stabilität: Im schlechtesten Weg durch alle drei Ketten bleiben 20 % vor Trost und 10 % nach einer Niederlage, ohne die Boni der Fokusse und ohne die Events aus #27, die beides verschieben können. Der Weg dorthin braucht dreimal die teuerste Wahl. `tools/tests/test_trost.py` prüft das.
- Eine Niederlage kostet rund 700 Rekruten (20.000 Tote mal 3,5 %).

## Flags und Variablen

| Name | Gelesen / geschrieben | Wirkung |
|---|---|---|
| `aot_trost_held`, `aot_trost_lost` | geschrieben | Genau eines davon, der Ausgang |
| `aot_trost_retaken` | geschrieben | Nach der Niederlage zurückerobert |
| `aot_trost_evacuated` | geschrieben | Wahl in Event 2 |
| `aot_trost_cadet_trusted`, `aot_trost_cadet_chained` | geschrieben | Höchstens eines davon, Wahl in Event 3 |
| `aot_trost_scheduled` | intern | Kette wurde gestartet |
| `aot_trost_lost_days` | intern | Tage seit der Niederlage |
| `aot_reclaim_failed`, `aot_reclaim_dead`, `aot_rose_fallen`, `aot_wave_number` | gelesen | siehe oben |
| `aot_refugees` | geschrieben | +30 oder +40 (Tausend) nach einer Niederlage |
| `aot_inf_*` | geschrieben | Summe bleibt unverändert |

## DLC

Kein DLC.

## Spieltest

`event aot_debug.62`, erst nach dem Fall von Wall Maria:

1. „Announce the battle“, dann „Break the gate now“. Die Festung in Trost steht auf 2, die Mission läuft 30 Tage.
2. Gewinnen: „Win“ oder 30 Tage halten. Die Festung steht auf 4, nach 14 Tagen kommt die Bilanz.
3. Neu starten und verlieren: Trost ohne Truppen lassen. Die Stadt fällt, das Spiel läuft weiter. „Lose“ zeigt nur die Events. Weil Trost dabei bei Paradis bleibt, meldet eine Woche später Event 6 die Rückeroberung.
4. Einmal ohne Debug von Oktober 1937 bis Januar 1938 laufen lassen.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Ob eine Welle mitten im Kampf endet, ist seit #24 offen und trifft Trost genauso.
- Ist die Rückeroberung von Trost gegen die stehenden Hordes machbar? Ungetestet, deshalb der Abzug nach 119 Tagen.
- `set_building_level` setzt die Stufe. Ob es auch Kampfschäden an der Festung repariert, ist ungeprüft.
- Hat der Spieler das Tor über Stufe 4 ausgebaut, setzt der Durchbruch es trotzdem auf 2 und der Sieg auf 4.
- Die KI von Paradis verlegt ihre ODM-Divisionen nicht gezielt nach Trost.
