# Tuning der ODM-Ausrüstung

- **Issue:** #19
- **Ort im Spiel:** Forschung, Reiter Infanterie, Knopf „ODM Gear Tuning“ über den Jahreszahlen

## Regeln

| Regler | Wert der Ausrüstung |
|---|---|
| Blades | Soft Attack |
| Nape Strike | Hard Attack und Piercing |
| Gas | Breakthrough |
| Formation | Defense |

Jeder Regler hat fünf Stufen: -25 %, 0 %, +10 %, +20 %, +30 %. Jede Stufe kostet einen Punkt, neutral ist Stufe 2. Wer auf -25 % geht, bekommt also einen Punkt zurück. Umverteilen ist kostenlos und jederzeit möglich.

Der Bonus gilt für `aot_odm_equipment` im ganzen Land, nicht pro Division. Die KI tunt nicht.

## Punkte vergeben

`aot_give_tuning_point = yes` im Scope PDS, z. B. in `completion_reward` oder `on_research_complete`. Der Effekt zeigt einen Tooltip und hört bei 5 Punkten auf. Zum Start gibt es 1 Punkt, die übrigen vergibt MVP-59.

## Technik

- 16 versteckte Ideen `aot_tune_<regler>_<stufe>_idea` mit `equipment_bonus` und `instant = yes`. Stufe 2 hat keine Idee.
- `aot_tune_<regler>` (1–5) und `aot_tuning_free` sind intern. Ändern nur über die Effekte in `common/scripted_effects/aot_tuning_effects.txt`.
- Das Fenster hängt per `parent_window_token = tech_infantry_folder` am Reiter. Keine vanilla-Datei ist überschrieben.
- Neue Ausrüstung für Special Forces muss zum Archetyp `aot_odm_equipment` gehören, sonst wirkt das Tuning nicht.
