# Kadettenkorps

- **Issue:** #32
- **Namespace:** `aot_cadets`
- **Zeitraum im Spiel:** Juni 1936 bis Oktober 1937 (Anzeige 845 bis 846)
- **Status:** umgesetzt, Balance ungetestet

## Zweck

Zwischen den Titanen-Wellen entscheidet der Spieler, wohin die neuen Kadetten gehen. Jede Wahl stärkt einen Zweig und schwächt die anderen.

## Ablauf

1. `aot_schedule_graduations` plant beim Spielstart vier Events: Juni 1936, Dezember 1936, Juni 1937 (`aot_cadets.1`) und Oktober 1937 (`aot_cadets.2`, 104. Jahrgang). Kein Puls.
2. `aot_start_graduation`: Jeder Zweig verliert 6 Punkte, höchstens bis 0. Die Summe wird zu drei Kontingenten.
3. Der Spieler vergibt sie einzeln in der Kategorie „Training Corps“ oder teilt alles im Event gleichmäßig auf.
4. Nach 30 Tagen teilt die Mission `aot_cadets_deadline` den Rest gleichmäßig auf. Die KI teilt sofort gleichmäßig auf.
5. Ist das letzte Kontingent vergeben, setzt `aot_update_branch_status` die Modifier und schickt Warnungen.

## Regeln im Detail

- Der Adel verliert und gewinnt durch Abschlüsse nichts.
- Kontingente sind ganze Punkte. Das letzte bekommt den Rest, damit die Summe genau 100 bleibt.
- „Gleichmäßig“ heißt: Der offene Rest wird gedrittelt, egal wie viele Kontingente noch offen sind.
- Während ein Jahrgang wartet, bleiben die alten Modifier aktiv.
- Beginnt ein neuer Abschluss, während noch Kontingente offen sind (nur per Debug), werden diese zuerst gleichmäßig verteilt.

## Events

Texte stehen in `localisation/*/aot_cadets_l_*.yml`.

| ID | Inhalt | Optionen |
|---|---|---|
| 1 | Ein Jahrgang schließt ab | a: selbst vergeben, b: gleichmäßig aufteilen |
| 2 | 104. Jahrgang, letzter vor Trost | wie 1 |
| 10, 12, 14 | Survey Corps, Garrison, Military Police vernachlässigt (unter 15) | Bestätigung, zeigt die Wirkung |
| 11, 13, 15 | Survey Corps, Garrison, Military Police dominant (ab 50) | Bestätigung, zeigt die Wirkung |

Warnungen kommen nur beim Überschreiten der Schwelle und nur für den Spieler.

## Wirkung

Die neun Modifier stehen in `common/dynamic_modifiers/aot_cadet_modifiers.txt`. „Dominant“ gilt zusätzlich zu „stark“.

Die Boni des Survey Corps nutzen `special_forces_training_time_factor` und `special_forces_attack_factor`. Sie wirken auf jede Einheit mit `special_forces = yes`, also auf die ODM-Infanterie aus #18, ohne dass dort etwas nötig ist. Die Verteidigung der Garrison (`army_infantry_defence_factor`) kann auch für ODM-Infanterie gelten, falls diese zur Kategorie Infanterie zählt.

## DLC

Kein DLC.

## Spieltest

`event aot_debug.50` startet Abschlüsse, `event aot_debug.1` zeigt die Werte und setzt sie zurück. Dreimal alle Kontingente ins Survey Corps: 15 → 27 → 39 → 51, die beiden anderen 30 → 24 → 18 → 12. Danach sind alle drei Warnungen erschienen.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Putsch und Revolte folgen mit MVP-33, ein eigenes Fenster mit MVP-62.
