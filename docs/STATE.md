# Gemeinsamer Zustand: Variablen und Flags

Hier steht jede Variable und jedes Flag, das mehr als ein Feature liest oder schreibt. Neue Einträge kommen im selben PR dazu, der sie einführt. Werte, die nur ein Feature intern braucht, gehören nicht hierher.

„angelegt“ heißt, `aot_init_shared_state` setzt den Startwert. „reserviert“ heißt, nur der Name steht fest, und das genannte Issue führt ihn ein.

## Variablen

| Variable | Scope | Bereich | Startwert | Bedeutung | Issue | Stand |
|---|---|---|---|---|---|---|
| `aot_wall_maria` | PDS | 0–100 | 100 | Integrität Wall Maria | #22 | angelegt |
| `aot_wall_rose` | PDS | 0–100 | 100 | Integrität Wall Rose | #22 | angelegt |
| `aot_wall_sina` | PDS | 0–100 | 100 | Integrität Wall Sina | #22 | angelegt |
| `aot_refugees` | PDS | ab 0 | 0 | Flüchtlinge in Tausend, die bisher einen Ring nach innen gezogen sind. Die Toten der Rückeroberung (#26) sind abgezogen, #27 darf den Wert senken | #22, #26, #27 | angelegt |
| `aot_hunger` | PDS | 0–99 | 15, einen Monatswechsel nach dem Fall von Maria | Hunger hinter Wall Rose, bestimmt die Stufe der Hungersnot. Nur über die Effekte im Abschnitt „Hungersnot“ ändern | #27 | angelegt |
| `aot_reclaim_dead` | PDS | 32–240 | 0 (nicht gesetzt) | Tote der gescheiterten Rückeroberung in Tausend | #26 | angelegt |
| `aot_knowledge` | PDS | 0–100 | 0 | Wissen über Titanen und Außenwelt | MVP-28 | angelegt |
| `aot_titan_pressure` | State | 0–100 | 20–40, zufällig beim Fall von Maria | Druck der Titanen auf ein Tor von Wall Rose (1089–1092). 1099–1102 tragen eine Kopie. Nur über `aot_change_titan_pressure` ändern | #24 | angelegt |
| `aot_wave_number` | TTN | 0–6, ganzzahlig | 0 (nicht gesetzt) | Zuletzt angekündigte Welle | #24, #28 | angelegt |
| `aot_wave_gate` | TTN | 1–4, ganzzahlig | 0 (nicht gesetzt) | Tor der letzten Welle: 1 Utopia, 2 Karanes, 3 Trost, 4 Krolva | #24, #28 | angelegt |
| `aot_titan_target` | TTN | 12–14 | 12 | Stehende Titanen-Divisionen, ohne Wellen. Setzt `aot_set_titan_target` nach Jahr | #21 | angelegt |
| `aot_inf_scout` | PDS | 0–100 | 15 | Einfluss Survey Corps | #32 | angelegt |
| `aot_inf_garrison` | PDS | 0–100 | 30 | Einfluss Garrison | #32 | angelegt |
| `aot_inf_mp` | PDS | 0–100 | 30 | Einfluss Military Police | #32 | angelegt |
| `aot_inf_nobility` | PDS | 0–100 | 25 | Einfluss des Adels | #32 | angelegt |
| `aot_cadet_contingents` | PDS | 0–3, ganzzahlig | 0 | Noch nicht vergebene Kontingente des laufenden Abschlusses | #32 | angelegt |
| `aot_cadet_pool` | PDS | 0–18, ganzzahlig | 0 | Einfluss, der auf die offenen Kontingente wartet | #32 | angelegt |
| `aot_tuning_points` | PDS | 0–5, ganzzahlig | 1 | Punkte für das Tuning der ODM-Ausrüstung insgesamt, auch die vergebenen. Nur über `aot_give_tuning_point` erhöhen | #19, MVP-59 | angelegt |

Startwerte der Mauern und des Wissens sind Platzhalter. Die Einfluss-Werte kommen aus #32 und sind im Spiel ungetestet.

### Regeln

- Die vier `aot_inf_*` ergeben zusammen immer 100. Wer einen Wert erhöht, senkt im selben Effekt einen anderen. Während ein Abschluss läuft (`aot_cadet_contingents` über 0) dürfen sie darunter liegen, dann gilt: Summe der vier plus `aot_cadet_pool` = 100.
- Nach jeder Änderung an `aot_inf_*` `aot_update_branch_status` aufrufen. Der Effekt setzt die Modifier der Zweige und warnt den Spieler. Der Adel ändert sich nur durch Events und Fokusse.
- `aot_clamp_shared_state` hält nur den Bereich 0–100 ein. Es repariert die Summe **nicht**.
- Mauern nur über die Effekte aus `docs/events/aot_walls.md` ändern, nicht direkt.
- Nach jeder Änderung an Mauern oder Wissen `aot_clamp_shared_state` aufrufen. Der Druck je State hat einen eigenen Effekt, siehe `docs/events/aot_waves.md`.
- Nicht gesetzte Variablen zählen in HoI4 als 0.

## Flags

| Flag | Art | Gesetzt wenn | Issue | Stand |
|---|---|---|---|---|
| `aot_shared_state_ready` | Country (PDS) | Startwerte wurden gesetzt; verhindert ein zweites Setzen | #4 | angelegt |
| `aot_maria_fallen` | Global | Wall Maria ist an die Titanen gefallen. Nur über `aot_breach_wall_maria` setzen | #22, #23 | angelegt |
| `aot_rose_fallen` | Global | wie oben für Wall Rose, nur über `aot_breach_wall_rose` | #22 | angelegt |
| `aot_sina_fallen` | Global | wie oben für Wall Sina, nur über `aot_breach_wall_sina` | #22 | angelegt |
| `aot_fall_people_first`, `aot_fall_gate_held`, `aot_fall_rose_sealed` | Country (PDS) | Was der Spieler nach dem Angriff auf Shiganshina zuerst tat: Menschen retten, Tor halten oder Wall Rose schließen. Genau eines ist gesetzt | #23 | angelegt |
| `aot_fall_truth_told`, `aot_fall_garrison_blamed`, `aot_fall_silenced` | Country (PDS) | Was Mitras über den Fall erzählt: Wahrheit, Schuld der Garrison oder nichts. Genau eines ist gesetzt | #23 | angelegt |
| `aot_reclaim_everyone`, `aot_reclaim_volunteers`, `aot_reclaim_few` | Country (PDS) | Wer in die Rückeroberung von Wall Maria geschickt wurde. Genau eines ist gesetzt | #26 | angelegt |
| `aot_reclaim_armed` | Country (PDS) | Die Flüchtlinge bekamen Gewehre mit | #26 | angelegt |
| `aot_reclaim_failed` | Country (PDS) | Die Rückeroberung ist gescheitert und abgeschlossen, regulär ab dem 27. März, spätestens Ende Juli 1937 | #26, #28 | angelegt |
| `aot_reclaim_names_read`, `aot_reclaim_called_heroes` | Country (PDS) | Was danach erzählt wird: jeder Name oder ein Heldentod mit Schuld beim Survey Corps. Genau eines ist gesetzt | #26 | angelegt |
| `aot_hunger_ready` | Country (PDS) | Hunger und Flüchtlings-Decisions sind aktiv, ab dem ersten Monatswechsel nach dem Fall von Maria | #27 | angelegt |
| `aot_trost_held`, `aot_trost_lost` | Country (PDS) | Ausgang der Schlacht um Trost, spätestens Januar 1938. Genau eines ist gesetzt | #28 | angelegt |
| `aot_trost_retaken` | Country (PDS) | Paradis hat Trost nach der Niederlage selbst zurückerobert | #28 | angelegt |
| `aot_trost_evacuated` | Country (PDS) | Die Kadetten brachten zuerst die Menschen aus Trost hinaus | #28 | angelegt |
| `aot_trost_cadet_trusted`, `aot_trost_cadet_chained` | Country (PDS) | Was mit Eren geschah: Pixis vertraut ihm oder er liegt in Ketten. Höchstens eines ist gesetzt, keines nach einer Niederlage in der ersten Woche | #28 | angelegt |
| `aot_basement_reached` | Global | „The Basement“ ist abgeschlossen; erst danach können Rose und Sina durch Integrität 0 fallen. Nur über den Effekt `aot_reach_basement` setzen, er deckt auch Name und Flagge von Marley auf | #8, #22, MVP-41 | angelegt |
| `aot_titan_wave_utopia`, `_karanes`, `_trost`, `_krolva` | Country (TTN) | Eine Welle greift dieses Tor an. Solange ein Flag gesetzt ist, greift die KI dort an, und es kommen keine neuen stehenden Divisionen. Löschen nur über `aot_end_titan_wave`, Abfrage über den Trigger `aot_titan_wave_active` | #21, #24 | angelegt |
| `aot_titan_gather_utopia`, `_karanes`, `_trost`, `_krolva` | Country (TTN) | Die 14 Tage Vorwarnung laufen, die Titanen sammeln sich vor diesem Tor. Abfrage über den Trigger `aot_titan_wave_gathering` | #24 | angelegt |
| `aot_pressure_ready` | Global | Druck und Modifier sind angelegt, höchstens eine Woche nach dem Fall von Maria | #24 | angelegt |

## Titanen erzeugen

Titanen-Divisionen entstehen nur über die Effekte `aot_spawn_*` in `common/scripted_effects/aot_titan_effects.txt`. Sie halten die Obergrenze von 24 Divisionen ein, Wellen eingeschlossen. Vorher im State-Scope die Temp-Variable `aot_spawn_count` setzen:

```
1105 = {
	set_temp_variable = { aot_spawn_count = 2 }
	aot_spawn_titan_packs = yes
}
```

`aot_breach_wall_maria` verlegt die Titanen danach selbst vor Wall Rose.

## Start-Mali von Paradis abbauen

Paradis startet mit vier Nationalgeistern (`common/ideas/aot_paradis_ideas.txt`). Drei davon haben drei Stufen. Fokusse und Events rufen im Scope PDS den passenden Effekt auf, jeder Aufruf nimmt eine Stufe weg, der dritte entfernt den Geist:

| Geist | Effekt | Stufen 1 / 2 / 3 |
|---|---|---|
| Idle Workshops | `aot_ease_idle_workshops` | Fabrikleistung und Bautempo -15 / -10 / -5 % |
| Neglected Regiments | `aot_ease_neglected_regiments` | Ausbildungszeit +30 / +20 / +10 %, Heereserfahrung -30 / -20 / -10 % |
| A Hundred Years of Peace | `aot_ease_hundred_years` | Kriegsunterstützung -15 / -10 / -5 %, Mobilisierungstempo -30 / -20 / -10 % |

Die neun Fokusse des Asts „Defense“ (#25) rufen jeden der drei Effekte genau dreimal auf und bauen so alle drei Geister vollständig ab. Ruft ein Event sie zusätzlich auf, laufen spätere Fokusse an dieser Stelle ins Leere. Aufbau des Baums: `docs/FOCUS_TREE.md`.

„Behind the Walls“ (`aot_behind_the_walls_idea`: Forschung -25 %, keine Bahn, Häfen, Werften und Flugplätze) bleibt, bis sich die Außenwelt öffnet. Wer sie öffnet, entfernt den Geist. Die Reiter für Panzer, Marine und Luftwaffe hängen am Flag `aot_basement_reached`.

## Hungersnot

Der Nationalgeist „Famine“ (`common/ideas/aot_famine_ideas.txt`) hat drei Stufen, Stufe 1 ist die schlimmste. Die Stufe folgt dem Hunger (`aot_hunger`, #27): ab 25 Stufe 3, ab 50 Stufe 2, ab 75 Stufe 1. Die Rückeroberung (#26) setzt am 20. Februar 1937 mindestens 75, oder 50, wenn bis dahin keine Hungersnot herrscht. Im Scope PDS nur über diese Effekte ändern:

- `aot_lower_famine`: Hunger -25, also eine Stufe besser, nach Stufe 3 ist der Geist weg
- `aot_raise_famine`: Hunger +25, also eine Stufe schlimmer
- `aot_empty_granaries`: Hunger auf mindestens 75, unter 25 nur auf 50
- `aot_change_hunger`: Hunger um `aot_hunger_change` ändern (Temp-Variable vorher setzen)

Ab der Rückeroberung bleiben je nach Wahl Stufe 1, 2 oder 3 übrig. Danach senken Ernte, Fokusse und „Aid the Refugees“ den Hunger weiter. Aufbau und Werte: `docs/events/aot_refugees.md`.

## Gemeinsame Dateien

| Datei | Inhalt |
|---|---|
| `common/on_actions/aot_on_actions.txt` | Einziger Einstieg für `on_startup`, monatliche Pulse und andere on_actions des Mods |
| `common/scripted_effects/aot_shared_effects.txt` | Effekte, die mehrere Features nutzen |
| `events/aot_debug_events.txt` | Debug-Events, Nummernkreise in `docs/TAGS.md` |

Effekte, die nur ein Feature braucht, kommen in eine eigene Datei `common/scripted_effects/aot_<thema>_effects.txt`. In die gemeinsamen Dateien kommt dann nur der Aufruf.
