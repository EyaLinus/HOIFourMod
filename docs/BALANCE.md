# Balance-Werte

Alle Stellschrauben der ersten zwei Jahre mit Fundstelle. Die Werte stehen im Script, diese Tabelle zeigt, wo man dreht. Wer einen Wert ändert, zieht ihn hier nach. **Alle Zahlen sind Startwerte.** Ergebnisse aus Spielläufen stehen in `docs/PLAYTEST_LOG.md`.

## Kampf

| Was | Wert | Datei |
|---|---|---|
| Startarmee | 8 Garrison, 2 ODM, zusammen 88.000 Mann | `history/units/aot_paradis_1936.txt` |
| ODM-Ausrüstung | Soft 11, Hard 11, Piercing 20, Defense 12, Breakthrough 12 | `common/units/equipment/aot_odm_equipment.txt` |
| Small / Large Titans / Abnormals | Soft 11 / 17 / 20, Hardness 10 / 70 / 30 %, Panzerung 0 / 21 / 10 | `common/units/equipment/aot_titan_equipment.txt` |
| Titanen auf offenem Land | Verteidigung +100 % (nur eigene Cores) | `common/ideas/aot_titan_ideas.txt` |
| Stehende Titanen | 12 Hordes, ab 1937 14, höchstens 24 mit Wellen | `common/scripted_effects/aot_titan_effects.txt` |
| Nachschub im Monat | 60 / 5 / 5 Titanen, ab 1937 100 / 15 / 10 | ebenda, `aot_titans_monthly` |
| Festung an den Toren | 4, Trost nach dem Durchbruch 2 | `tools/paradis_map/layout.toml`, `aot_trost_effects.txt` |

## Wellen und Mauern

| Was | Wert | Datei |
|---|---|---|
| Druck je Tor | Start 20–40, +4 im Monat (+2 ab Garrison 40, +6 unter 15), Welle überstanden -35 | `common/scripted_effects/aot_wave_effects.txt` |
| Druck 100 | -20 % Fabriken und Rohstoffe, -10 % Rekruten | ebenda, `aot_apply_pressure_here` |
| Warnung Wellen 1–5 | Tag 90, 212, 365, 485, 577, je nach Druck früher oder später | ebenda, `aot_calculate_wave_due` |
| Zusammensetzung | siehe `docs/events/aot_waves.md` | ebenda, `aot_spawn_wave_here` |
| Dauer, Abstand | höchstens 30 Tage, mindestens 90 Tage zwischen Angriffen | ebenda, `common/scripted_triggers/aot_wave_triggers.txt` |
| Sicherheitsnetz | unter 45.000 Mann oder Wall Rose unter 20 | `common/scripted_triggers/aot_wave_triggers.txt` |
| Mauerpflege | +2 im Monat (+4 / +1 nach Garrison), Reparatur 50 PP, 5.000 Mann, +15 | `aot_wall_effects.txt`, `common/decisions/aot_wall_decisions.txt` |
| Durchbruch | Wall Rose -15, Trost -25 | `aot_wave_effects.txt`, `aot_trost_effects.txt` |

## Wirtschaft, Menschen, Hunger

| Was | Wert | Datei |
|---|---|---|
| Fabriken, Rohstoffe | siehe `docs/PARADIS_MAP.md` | `tools/paradis_map/layout.toml` |
| Start-Mali | siehe `docs/STATE.md` | `common/ideas/aot_paradis_ideas.txt` |
| Rekruten | „Call to the Walls“ +1 %, später +1,5 % | `common/ideas/aot_focus_ideas.txt` |
| Hunger | +1 je 100.000 Flüchtlinge (höchstens 6), Fokusse je -1, Ernte -15, Hilfe 50 PP für -10 | `aot_refugee_effects.txt`, `events/aot_refugees_events.txt`, `common/decisions/aot_refugee_decisions.txt` |
| Hungersnot | -3 / -6 / -9 % Fabriken, -2 / -4 / -6 % Stabilität | `common/ideas/aot_famine_ideas.txt` |
| Rückeroberung | 240.000 / 120.000 / 40.000 Tote | `aot_reclaim_effects.txt` |

## Kadetten und Tuning

| Was | Wert | Datei |
|---|---|---|
| Einfluss am Start | Scouts 15, Garrison 30, MP 30, Adel 25 | `aot_shared_effects.txt` |
| Schwellen | unter 15 vernachlässigt, ab 40 stark, ab 50 dominant | `aot_cadet_effects.txt` |
| Boni | siehe Datei | `common/dynamic_modifiers/aot_cadet_modifiers.txt` |
| Tuning | 1 Punkt am Start, Stufen -25 / 0 / +10 / +20 / +30 % | `aot_tuning_effects.txt`, `common/ideas/aot_tuning_ideas.txt` |

Dateien ohne Ordner liegen in `common/scripted_effects/`.

## Gerechnet, nicht gespielt

Stand 26.12.2026, vereinfachtes Kampfmodell ohne Taktiken, Generäle und Nachschub. Es zeigt Verhältnisse, keine Vorhersagen.

- **Wellen:** Zwei Garrison mit Cannons und zwei ODM hielten in allen Rechnungen zu den Wellen 3, 5 und 6.
- **Tuning:** „Alles in Formation“ ist nie vorn. In Trost liegen zwei Punkte in Nape Strike vorn, „alles in Formation“ ist dort am schlechtesten (Rest-Organisation 34 statt 60 %). In den Wellen 3 und 5 macht das Tuning mit nur einem Punkt fast keinen Unterschied.
- **Kadetten:** Gleichmäßig verteilt bleibt jeder Zweig, wo er ist, und niemand wird stark. Alles an die Garrison macht sie nach dem ersten Jahrgang stark (42), dafür fällt das Survey Corps unter 15 und seine Angriffe verlieren 10 %. Es ist also ein Tausch, keine klare beste Wahl.
- **Offensive:** Ohne Bonus der Titanen schlug die ganze Armee drei Hordes immer. Mit +100 % gewinnen zwei ODM und vier Garrison auch gegen zwei Hordes nicht. Die volle Armee mit Cannons (drei ODM, sechs Garrison) schlägt zwei Hordes weiterhin und drei in etwa einem von drei Fällen. Ob die KI rechtzeitig verstärkt, zeigt erst das Spiel.
