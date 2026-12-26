# Zufallsevents

- **Issue:** #27
- **Namespace:** `aot_random`
- **Zeitraum im Spiel:** ab März 1936 (Anzeige 845), ohne Ende
- **Status:** umgesetzt, im Spiel ungetestet, vom Maintainer noch **nicht** gelesen

## Zweck

Zwischen den Story-Momenten soll genug passieren. Jedes Event ist eine kleine Wahl zwischen zwei Übeln: drei zum Mauerkult, vier zur Hungersnot, drei zu den Adligen.

## Ablauf

- Jeden Monat kommt mit 60 % Wahrscheinlichkeit eines der möglichen Events, 1 bis 25 Tage nach dem Monatswechsel. Das sind im Schnitt etwa 7 im Jahr.
- Ein gewähltes Event ist 365 Tage gesperrt (`aot_random_<nr>_recent`, läuft von selbst ab). Alle möglichen Events sind gleich wahrscheinlich.
- Die Bedingung gilt beim Auswählen. Bis zum Erscheinen kann sie sich ändern, das stört nur im Text.
- Neues Event: Eintrag in `aot_fire_random_event`, Trigger in `aot_random_triggers.txt`, Event und Texte. `tools/tests/test_refugees.py` prüft, dass nichts davon fehlt.

## Events

Alle sind sichtbare country_events für PDS ohne Sofort-Effekte und Folge-Events. Bilder sind Platzhalter aus vanilla.

### `aot_random.1`: A Sermon on the Scaffolding

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_conference`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Lasst sie zu Ende singen. | Stabilität +3 %, Wall Rose -5 Integrität | 50 |
| b: Räumt das Gerüst. Höflich, wenn es geht. | Stabilität -2 %, Wall Rose +5 Integrität | 50 |

### `aot_random.2`: Cannons on Holy Stone

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_conference`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Die Geschütze bleiben, wo sie sind. | Stabilität -2 %, Kriegsunterstützung +4 % | 50 |
| b: Nur an Feiertagen. Die Mannschaften brauchen ohnehin Ruhe. | Stabilität +3 %, Kriegsunterstützung -3 % | 50 |

### `aot_random.3`: Soup and Scripture

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_read_write`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Ein voller Magen verträgt eine Predigt. | Hunger -5, Kriegsunterstützung -3 % | 50 |
| b: Wir bezahlen eigene Küchen. | Hunger -5, politische Macht -30 | 50 |

### `aot_random.4`: The Bakery in Karanes

- **Bedingung:** Hunger ab 25
- **Bild:** `GFX_report_event_generic_riot`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Schickt die Militärpolizei. | Stabilität -2 %, 5 Einfluss von der Garrison zur Military Police | 40 |
| b: Öffnet den Speicher. Mitras erklären wir es später. | Hunger -5, politische Macht -30 | 60 |

### `aot_random.5`: Forty Carts of Grain

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_train`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Folgt den Stiefeln. | Stabilität +2 %, politische Macht -30 | 60 |
| b: Schreibt es ab. Wir haben niemanden übrig. | Hunger +5 | 40 |

### `aot_random.6`: Fever in the Camps

- **Bedingung:** mindestens 50.000 Flüchtlinge, Wall Rose steht
- **Bild:** `GFX_report_event_generic_read_write`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Schickt jeden Arzt, den Mitras entbehren kann. | politische Macht -40 | 60 |
| b: Riegelt die Lager ab. | Stabilität -4 % | 30 |
| c: Fieber vergehen. | 4.000 Flüchtlinge sterben | 10 |

### `aot_random.7`: The Strip along the Wall

- **Bedingung:** Hunger ab 25
- **Bild:** `GFX_report_event_generic_army`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Pflügt ihn um. Die Soldaten können helfen. | Hunger -5, Manpower -3.000 | 50 |
| b: Der Streifen bleibt frei. | Kriegsunterstützung +2 % | 50 |

### `aot_random.8`: The Deer of Northern Sina

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_conference`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Reißt die Zäune ein. Der Aufklärungstrupp kann durch Wälder reiten. | Hunger -5, politische Macht -40, 5 Einfluss vom Adel zum Survey Corps | 50 |
| b: Eine Urkunde ist eine Urkunde. | politische Macht +30, Stabilität -2 % | 50 |

### `aot_random.9`: A Generous Offer

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_read_write`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Pferde sind Pferde. | politische Macht +50, 5 Einfluss vom Survey Corps zum Adel | 50 |
| b: Die Karten sind nicht zu verkaufen. | Kriegsunterstützung +2 % | 50 |

### `aot_random.10`: A Letter without a Sender

- **Bedingung:** immer
- **Bild:** `GFX_report_event_generic_read_write`

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Verhaftet ihn. Die Hauptstadt will Ruhe. | Stabilität +3 %, 5 Einfluss von der Garrison zur Military Police | 40 |
| b: Verbrennt den Brief und sucht den Absender. | politische Macht -30 | 60 |

Die Texte stehen in `localisation/*/aot_random_l_*.yml`. Hat ein Zweig weniger als 5 Einfluss, wandert nichts. Option a in Event 7 gibt es nur mit 3.000 freier Manpower.

## DLC

Kein DLC.

## Spieltest

1. 1937 auf Geschwindigkeit 5 laufen lassen. `game.log` nennt jedes Event mit „aot: random event“.
2. `event aot_debug.70`, „Fire a random event“, oder einzeln `event aot_random.<nr>`.

## Offene Punkte

- Alle Zahlen sind Startwerte, auch die Häufigkeit.
- Unsicher: Ist in `random_list` jedes Gewicht 0, sollte nichts passieren. Das ist aus dem Gedächtnis und wird im Spiel geprüft.
