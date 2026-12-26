# Titanen-Druck und Wellen

- **Issue:** #24
- **Namespace:** `aot_waves`
- **Zeitraum im Spiel:** ab dem Fall von Wall Maria bis November 1937
- **Status:** umgesetzt, im Spiel ungetestet

## Zweck

Zwischen Shiganshina und Trost soll Paradis nie ganz sicher sein. Der Spieler sieht, welches Tor gefährdet ist, und hat vor jeder Welle zwei Wochen Zeit.

## Druck

- Jedes Tor von Wall Rose hat einen Druck von 0 bis 100. Er beginnt mit 20 bis 40.
- Er steigt pro Monat um 4, bei einem Einfluss der Garrison ab 40 um 2, unter 15 um 6. Eine überstandene Welle senkt ihn am Tor um 35, ein Durchbruch nicht.
- Er wirkt auf den District und das Viertel dahinter. Bei 100 sind es -20 % Fabriken und Rohstoffe und -10 % Rekruten. Mehr Rekruten zu nehmen wäre riskant, weil Paradis nach dem Aufstellen der Armee rechnerisch nur rund 5.000 übrig hat.
- Die Werte stehen in der Decision-Kategorie „The Titan Threat“.

## Wellen

| Welle | Warnung nach Plan | Angriff nach Plan | Verschiebung in Tagen | Angreifer |
|---|---|---|---|---|
| 1 | Tag 90 | April 1936 | -45 bis +45 | 2 Titan Packs |
| 2 | Tag 212 | August 1936 | -45 bis +45 | 2 Titan Packs, 1 Charging Horde |
| 3 | Tag 365 | Januar 1937 | -45 bis +45 | 2 Charging Hordes, 1 Abnormal Pack |
| 4 | Tag 485 | Mai 1937 | -45 bis +20 | 2 Heavy Packs, 1 Charging Horde |
| 5 | Tag 577 | August 1937 | -45 bis +20 | 3 Charging Hordes, 1 Heavy Pack |
| 6 | #28 | November 1937 | – | 2 Heavy Packs, 2 Charging Hordes, 1 Abnormal Pack |

- Ein wöchentlicher Takt (`on_weekly_TTN`) prüft, ob die nächste Welle fällig ist. Termine sind deshalb auf eine Woche genau.
- Ziel ist das Tor mit dem höchsten Druck, aber nie zweimal nacheinander dasselbe. Welle 5 verschont Trost, damit das Finale dort nicht vorweggenommen wird.
- Druck 50 hält den Plan ein, 100 zieht die Welle 45 Tage vor, ein niedriger Druck verzögert sie. Wellen 4 und 5 rutschen höchstens 20 Tage, sonst käme Welle 5 Trost zu nahe.
- Zwischen zwei Warnungen liegen mindestens 91 Tage, auch zwischen Spielstart und der ersten.
- Nach dem 1. September 1937 kündigt der Plan nichts mehr an. Eine Welle, die durch Durchbruch oder Sicherheitsnetz so lange wartet, entfällt.

## Ablauf einer Welle

1. Warnung (`aot_waves.1`): Die Divisionen entstehen vor dem Tor, die KI zieht Einheiten dort zusammen.
2. Nach 14 Tagen beginnt der Angriff. Ab da prüft ein verstecktes Event jeden Tag den Stand.
3. Fällt die Stadt des Districts, ist das ein Durchbruch (`aot_waves.3`): Wall Rose verliert 15 Integrität, die Welle endet, und 90 Tage lang beginnt kein Angriff. Nach 60 Tagen räumen die Titanen den District, falls er noch besetzt ist (`aot_waves.4`).
4. Sonst endet die Welle nach 30 Tagen (`aot_waves.2`). Titanen, die nur das Tor halten, müssen es wieder verlassen.

`aot_end_titan_wave` beendet jede Welle. Der Effekt schaltet die KI ab, löscht den Überschuss und nimmt den Titanen vor dem Tor 95 % der Organisation (`aot_exhaust_titans_at_gate`). Der letzte Schritt war im Issue nur als Ersatz gedacht. Er läuft immer, weil auch die stehenden Hordes am Tor kämpfen und ihre Kämpfe das Löschen anderer Divisionen überdauern würden.

Nach dem Ende einer Welle prüft der Wochentakt, ob noch Titanen in einem District oder im Viertel dahinter stehen, ohne dass sie dort sein sollen (`aot_sweep_stray_titans`). Sie werden hinausgesetzt. Sonst käme nie wieder eine Welle. Während einer Welle, in der Pause nach einem Durchbruch und in einem verlorenen Trost greift das nicht.

## Sicherheitsnetz

Es kommt keine neue Welle, und eine laufende endet, wenn Paradis weniger als 45.000 Mann in der Armee hat (die Hälfte der Startarmee) oder Wall Rose unter 20 Integrität fällt. Solange Titanen in einem District stehen, kommt ebenfalls keine neue.

## Effekte für andere Features

```
# Druck an einem Tor ändern (#27, MVP-32)
set_temp_variable = { aot_pressure_change = -10 }
1091 = { aot_change_titan_pressure = yes }

# Welle 6 in Trost (#28), beendet den Plan
if = {
	limit = { aot_titan_wave_possible = yes }
	TTN = { aot_announce_trost_wave = yes }
}
```

`aot_titan_wave_possible` prüft Abstand, Pause nach Durchbruch und Sicherheitsnetz. Trost wartet darauf höchstens bis zum 1. Dezember 1937. Welle 6 hat eigene Texte, ein eigenes Ende und kein Sicherheitsnetz, siehe `docs/events/aot_trost.md`.

## Events

Texte stehen in `localisation/*/aot_waves_l_*.yml`.

| ID | Inhalt | Optionen |
|---|---|---|
| 1 | Warnung mit Tor und Titanen-Typen | a: Bestätigung |
| 2 | Angriff vorbei, Tor gehalten | a: Bestätigung |
| 3 | Durchbruch in den District | a: Bestätigung |
| 4 | Titanen verlassen den District | a: Bestätigung |
| 90–92 | Versteckte Zeitgeber auf TTN: Angriff, tägliche Prüfung, Räumung | – |

## DLC

Kein DLC.

## Spieltest

1. `event aot_debug.30`, Wall Maria durchbrechen.
2. `event aot_debug.40`, Welle 1 ankündigen. Die Warnung nennt Tor und Typen, 14 Tage später beginnt der Angriff, nach spätestens 30 Tagen ist er vorbei.
3. `event aot_debug.40`, Druck auf 100. Der Modifier steht im Tooltip der Tor-States und der Viertel dahinter.

## Offene Punkte

- Alle Zahlen sind Startwerte.
- Endet die Welle mitten im Kampf? Der Organisationsschaden wirkte in einem Lauf, das Löschen im Kampf ist nicht getestet.
- Wirkt `set_province_controller` für beide Provinzen, und fällt der State danach an Paradis zurück?
- Wie rundet das Spiel `local_factories` bei Districts mit nur einer Fabrik?
- Die KI von Paradis verlegt ihre ODM-Divisionen nicht gezielt zum bedrohten Tor.
