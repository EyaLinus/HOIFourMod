# Flüchtlinge und Hungersnot

- **Issue:** #27
- **Namespace:** `aot_refugees`
- **Zeitraum im Spiel:** ab Februar 1936 (Anzeige 845)
- **Status:** umgesetzt, im Spiel ungetestet, vom Maintainer noch **nicht** gelesen

## Zweck

Die Flüchtlinge aus Wall Maria helfen zuerst und kosten danach. Der Spieler bekommt im Februar 1936 Rekruten oder Zeit, den Rest der zwei Jahre muss er die Menschen ernähren.

## Hunger

`aot_hunger` (PDS, 0–99) beginnt mit 15 im ersten Monat nach dem Fall von Wall Maria. Jeden Monat ändert er sich so:

| Posten | Pro Monat |
|---|---|
| Je 100.000 Flüchtlinge (`aot_refugees`) | +1, zusammen höchstens +6 |
| Fokus „Open the Storehouses“ | -1 |
| Fokus „Work for the Displaced“ | -1 |

Dazu kommen die Ernte, die Decision und Zufallsevents. Der Hunger bestimmt die Stufe des Nationalgeists „Famine“ aus #26:

| Hunger | Stufe | Stabilität | Fabrikleistung | Bevölkerungswachstum |
|---|---|---|---|---|
| unter 25 | kein Geist | – | – | – |
| 25–49 | 3 | -2 % | -3 % | -20 % |
| 50–74 | 2 | -4 % | -6 % | -40 % |
| ab 75 | 1 | -6 % | -9 % | -60 % |

Für die Story ändern `aot_lower_famine` und `aot_raise_famine` den Hunger um 25, also um eine Stufe. `aot_empty_granaries` (#26) setzt ihn auf mindestens 75. Die Skala endet bei 99, damit zwei Stufen Entlastung auch vom Höchstwert aus zwei Stufen sind.

Der Geist wirkt nicht auf Rekruten und Kampfwerte, weil der Vorrat an Rekruten knapp ist und die Wellen auf die Grundwerte gerechnet sind.

## Decision „Aid the Refugees“

Kategorie „The Refugees“, zeigt Flüchtlinge, Hunger und Änderung pro Monat. Kostet 50 politische Macht, senkt den Hunger nach 30 Tagen um 10, danach 30 Tage Pause. Dauerhaft genutzt sind das -5 pro Monat für etwa die Hälfte der politischen Macht (geschätzt).

## Ablauf

1. Erster Monatswechsel nach dem Fall von Wall Maria: Hunger beginnt, `aot_refugees.1` erscheint, die Ernten werden geplant.
2. `aot_refugees.3` 215 und 580 Tage danach, regulär Anfang September 1936 und 1937.
3. `aot_refugees.2`, wenn beim Monatswechsel der Geist „Famine“ neu da ist, höchstens einmal in 365 Tagen.
4. `aot_refugees.4`, wenn er beim Monatswechsel wieder weg ist, ebenfalls höchstens einmal in 365 Tagen.

Ohne Eingreifen steht der Hunger vor der ersten Ernte bei 35 bis 45. Mit Decision und beiden Fokussen endet die Hungersnot nach der Rückeroberung bis Ende 1937, außer es gingen nur wenige: Dann bleibt meist Stufe 3. Ohne jedes Eingreifen endet sie nie. `tools/tests/test_refugees.py` rechnet das nach. Am 20. Februar 1937 hebt die Rückeroberung (#26) ihn auf mindestens 75. Wie es weitergeht, hängt vor allem von der Wahl dort ab, weil mit den Flüchtlingen auch der monatliche Anstieg sinkt.

## Event `aot_refugees.1`: The Camps behind Wall Rose

- **Art:** country_event, sichtbar, Empfänger PDS
- **Auslöser:** `aot_monthly_refugees`
- **Bild:** `GFX_report_event_generic_train` (Platzhalter)

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Zur Garrison | Manpower +8.000, Hunger +5 | 50 |
| b: Auf die Felder | Manpower +2.000, Hunger -5 | 40 |
| c: Lager bleiben geschlossen | politische Macht +50, Stabilität -3 % | 10 |

## Event `aot_refugees.2`: Short Rations

- **Art:** country_event, sichtbar, Empfänger PDS
- **Auslöser:** `aot_monthly_refugees`, setzt `aot_famine_told` für 365 Tage
- **Bild:** `GFX_report_event_generic_riot` (Platzhalter)

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Gleiche Rationen für alle, auch in Mitras | Hunger -5, politische Macht -30 | 50 |
| b: Zuerst die Soldaten | Kriegsunterstützung +3 %, Stabilität -3 % | 30 |
| c: Darüber wird nicht gesprochen | Stabilität +2 %, Hunger +5 | 20 |

## Event `aot_refugees.3`: Harvest behind Wall Rose

- **Art:** country_event, sichtbar, Empfänger PDS, nicht nach dem Fall von Wall Rose
- **Bild:** `GFX_report_event_generic_read_write` (Platzhalter)

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Alles in die Lager | Hunger -15 | 60 |
| b: Ein Teil bleibt in den Speichern der Garrison | Hunger -10, Kriegsunterstützung +3 % | 40 |

## Event `aot_refugees.4`: Bread for Everyone

- **Art:** country_event, sichtbar, Empfänger PDS
- **Bild:** `GFX_report_event_generic_military_parade` (Platzhalter)

| Option | Effekte | KI-Gewicht |
|---|---|---|
| a: Weiter so | Stabilität +3 % | 1 |

Die Texte stehen in `localisation/*/aot_refugees_l_*.yml`.

## Effekte für andere Features

Im Scope PDS, in sichtbaren Optionen in `hidden_effect`:

```
set_temp_variable = { aot_hunger_change = -10 }
aot_change_hunger = yes
```

## Flags und Variablen

| Name | Gelesen / geschrieben | Wirkung |
|---|---|---|
| `aot_hunger` | geschrieben | siehe oben, nur über `aot_change_hunger` und die Effekte darauf ändern |
| `aot_hunger_growth` | geschrieben | Änderung pro Monat, nur zur Anzeige und für den Monatstakt |
| `aot_hunger_ready` | geschrieben | Hunger ist angelegt |
| `aot_famine_running`, `aot_famine_told`, `aot_famine_over_told` | intern | steuern Event 2 und 4 |
| `aot_refugees` | gelesen | siehe `docs/STATE.md` |

## DLC

Kein DLC.

## Spieltest

1. Neues Spiel, bis zum 1. Februar 1936 laufen lassen: `aot_refugees.1` erscheint, die Kategorie „The Refugees“ zeigt Hunger 15.
2. `event aot_debug.70`: Hunger ±25. Der Geist „Famine“ wechselt bei 25, 50 und 75.
3. „Aid the Refugees“ wählen: nach 30 Tagen Hunger -10.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Die Rückeroberung setzt den Hunger auch dann auf mindestens 75, wenn der Spieler ihn vorher klein gehalten hat. Das verlangt die Story aus #26.
- Im Fokusbaum steht nicht, dass zwei Fokusse den Hunger senken. Die Kategorie „The Refugees“ nennt es.
