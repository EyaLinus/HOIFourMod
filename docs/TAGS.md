# Länder-Tags und Namespaces

Vor Benutzung hier eintragen (eigener kleiner PR), damit parallele Threads nicht kollidieren. Diese Datei reserviert nur Namen: Angelegt werden die Länder in den genannten Issues.

## Tags

| Tag | Land | Etappe | Issue |
|---|---|---|---|
| PDS | Paradis | 1 | #8 |
| MRL | Marley | 1 | #8 |
| TTN | Titanen (Gegner, nicht spielbar) | 1 | #8 |
| HIZ | Hizuru | 3 | MVP-58 |
| MEA | Mid-East Alliance | 3 | MVP-58 |

Marleys Kolonien bekommen ihre Tags erst mit MVP-58, weil ihre Zahl noch nicht feststeht.

Geprüft gegen HoI4 1.20.2.1: Keiner der Tags kommt in `common/country_tags/` oder `common/country_tag_aliases/` vor.

Regeln für neue Tags:

- Drei Zeichen, Großbuchstaben, gegen beide Ordner oben prüfen. Aliase wie `SPA` oder `VIC` zählen als belegt.
- `D01` bis `D75` sind für Bürgerkriege reserviert.
- `PAR` ist Paraguay und `MAR` sieht wie Marokko (`MOR`) aus. Deshalb `PDS` und `MRL`.
- Ein Tag darf im Script erst vorkommen, wenn das Land angelegt ist.

## Event-Namespaces

Muster: ein Namespace je Thema, Datei `events/<namespace>_events.txt`. „geplant“ heißt, die Datei gibt es noch nicht.

| Namespace | Thema | Issue | Stand |
|---|---|---|---|
| aot_example | Beispiel, vor Release löschen | #1 | vorhanden |
| aot_debug | Debug-Events, nur per Konsole | #4 | vorhanden |
| aot_walls | Mauern: Durchbruch, Reparatur | #22 | vorhanden |
| aot_waves | Titanen-Wellen: Warnung, Beginn, Ende | #24 | vorhanden |
| aot_cadets | Kadettenkorps: Abschlüsse, Warnungen | #32 | vorhanden |
| aot_shiganshina | Fall von Shiganshina | #23 | vorhanden |
| aot_reclaim | Gescheiterte Rückeroberung 846 | #26 | vorhanden |
| aot_refugees | Flüchtlinge und Hungersnot | #27 | vorhanden |
| aot_random | Zufallsevents | #27 | vorhanden |
| aot_trost | Schlacht um Trost | #28 | vorhanden |
| aot_knowledge | Wissen-Schwellen | MVP-28 | geplant |
| aot_expedition | Expeditionen | MVP-32 | geplant |
| aot_regiments | Einfluss, Loyalität, Putschrisiko | MVP-33 | geplant |
| aot_female_titan | Female Titan, Stohess, Alarm in Wall Rose | MVP-39 | geplant |
| aot_coup | Putsch gegen die Krone | MVP-40 | geplant |
| aot_basement | Operation Shiganshina, „The Basement“ | MVP-41 | geplant |
| aot_marley | Kontakt und Krieg mit Marley, MVP-Ende | MVP-48 | geplant |

## Nummern der Debug-Events

Alle Debug-Events stehen in `events/aot_debug_events.txt`. Jedes System hat dort einen eigenen Abschnitt und einen eigenen Nummernkreis, damit parallele PRs nicht an derselben Stelle schreiben.

| IDs | System | Issue |
|---|---|---|
| aot_debug.1–9 | Gemeinsamer Zustand | #4 |
| aot_debug.10–19 | Einheiten, Start-Mali | #18, #20 |
| aot_debug.20–29 | Titanen-Tag und Spawns | #21 |
| aot_debug.30–39 | Mauern | #22 |
| aot_debug.40–49 | Druck und Wellen | #24 |
| aot_debug.50–59 | Kadettenkorps | #32 |
| aot_debug.60–69 | Story: Shiganshina, Rückeroberung, Trost | #23, #26, #28 |
| aot_debug.70–79 | Flüchtlinge und Zufallsevents | #27 |
| aot_debug.80–99 | Expeditionen, Wissen | MVP-28, MVP-32 |
| aot_debug.100–109 | Tuning der ODM-Ausrüstung | #19 |
