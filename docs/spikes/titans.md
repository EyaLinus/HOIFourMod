# Spike: Titanen-Tag, Mauern und Bonus gegen einen Tag (#5)

Ergebnis von 20 automatischen Testläufen in HoI4 1.20.2.1, dazu ein kurzer Vorlauf. Der Testmod war getrennt vom Mod: Karten-Prototyp mit einem Mauerring und vier Toren, zwei Test-Länder, Vanilla-Infanterie als Titanen. Beide Seiten steuerte die KI. Gemessen wurde über tägliche Einträge in `game.log`.

Die meisten Aussagen stützen sich auf einen oder zwei Läufe. Kämpfe hat niemand mit eigenen Augen gesehen, auch der Kampf-Tooltip ist nicht geprüft.

## Kurzfassung

| Annahme | Ergebnis |
|---|---|
| Titanen-Tag ohne Industrie hält Gebiet und bleibt passiv | geht |
| Angriff nur während einer Welle und nur am gewählten Tor | Tor: geht. Zeitpunkt: verspätet, und die Welle läuft nach dem Abschalten weiter |
| Targeted Modifier gegen einen Tag | geht nur teilweise: Der Angreifer profitiert, der Verteidiger nicht |
| Ring aus unpassierbaren States, Durchgang nur am Tor | geht |
| Festungen per Event entfernen, Divisionen dahinter erzeugen | geht |
| Vom Südhafen durch Shiganshina nach Mitras | geht, aber die KI rückt sehr langsam vor |

## Titanen-Tag und KI

- Der Krieg begann per `declare_war_on` in `on_startup`. Ohne eigene KI-Strategie gab es ab Tag 16 Verluste durch Angriffe (ein Lauf).
- Mit der Strategie unten gab es vor der ersten Welle in keinem Lauf Verluste, im längsten Fall 70 Tage lang.
- Nur `execute_order = no` reicht vermutlich nicht: Laut Vanilla-Dokumentation erlaubt `manual_attack` (Vorgabe `yes`) kleine Angriffe außerhalb der Pläne. Getestet sind nur beide zusammen.
- Versorgung: Außerhalb der Mauer gab es keinen Versorgungsknoten. Mit dem Nationalgeist `out_of_supply_factor = -1`, `attrition = -1`, `no_supply_grace = 720`, `supply_consumption_factor = -0.99` blieben die Titanen 240 Tage lang bei mindestens 80 % Stärke. Ohne den Geist ist es nicht getestet.
- In den Angriffsläufen wuchsen die Titanen von 12 auf 16 Divisionen. Der Testmod hatte ihnen 5.000 Gewehre ins Lager gelegt, damit hat die KI vermutlich selbst ausgebildet.
- Als die Menschen in einem Lauf kapitulierten, folgte ein Friedensvertrag, und die Titanen annektierten sie. Der Krieg endet also ohne Gegenmaßnahme.

```
aot_titans_hold = {
	allowed = { tag = TTN }
	enable = { always = yes }
	abort_when_not_enabled = yes
	ai_strategy = {
		type = front_control
		country_trigger = { always = yes }
		priority = 10
		ordertype = front
		execute_order = no
		manual_attack = no
	}
	# same block again with ordertype = invasion
}
```

## Wellen

Eine zweite Strategie mit `state = <Tor-State>`, `priority = 100`, `execute_order = yes`, `execution_type = rush` und `front_unit_request` auf denselben State löst den Angriff aus. `enable` hängt an einem Flag.

`front_control` kennt States, aber keine Provinzen. **Jedes Tor braucht deshalb einen eigenen State.** Die Karte erfüllt das, siehe `docs/PARADIS_MAP.md`.

| Welle | Vorlauf | Erster Schaden am Tor nach Wellenbeginn | Ende |
|---|---|---|---|
| Westen, Lauf 1 | keiner | 26 Tage | nur abgeschaltet: Kämpfe noch ca. 22 Tage |
| Osten, Lauf 1 | keiner | 7 Tage | nur abgeschaltet: Verluste noch ca. 4 Tage |
| Westen, Lauf 2 | Einheiten 14 Tage vorher angefordert | 1 bis 7 Tage, nicht eindeutig | Titanen wegteleportiert: 1 bis 2 Tage |
| Westen, Lauf 3 | 14 Tage vorher angefordert und Divisionen erzeugt | 4 bis 5 Tage | nur abgeschaltet, Löschen schlug fehl: Kämpfe noch ca. 90 Tage |
| Osten, Lauf 3 | wie oben | 10 Tage | 95 % Organisationsschaden: 1 bis 2 Tage |

Die Ostwelle in Lauf 2 ist nicht auswertbar, weil dort Menschen außerhalb der Mauer standen.

- Andere Tore wurden während einer Welle nicht erkennbar angegriffen. In Lauf 3 überschnitten sich allerdings die Nachkämpfe im Westen mit der Ostwelle.
- **Eine Welle endet nicht von selbst.** Das Flag zu löschen genügt nicht.
- Teleportieren beendet sie, leert aber die Front. Die KI der Menschen verließ daraufhin die Mauer und besetzte eine Provinz, obwohl sie dieselbe passive Strategie hatte.
- **Nachtrag aus #18:** `delete_units` löscht die Divisionen einer Vorlage zuverlässig, wenn sie anders aufgebaut ist. Dafür reicht eine andere Anordnung derselben Bataillone. Getestet mit fünf Titanen-Vorlagen außerhalb von Kämpfen (ein Lauf).
- `damage_units` mit `org_damage = 0.95` hat in einem Lauf eine Welle beendet, danach blieb es 60 Tage ruhig.
- `delete_units` mit der Vorlage der Welle löschte in zwei Läufen nichts. Im ersten waren Wellen- und Standard-Vorlage gleich aufgebaut, und im Spielstand fehlte die Wellen-Vorlage. Vermutlich legt das Spiel gleiche Vorlagen zusammen.
- Im zweiten Lauf hatte die Welle eine eigene Vorlage mit 7 statt 8 Bataillonen. 44 Tage nach dem Erzeugen wurde gelöscht, wieder ohne Wirkung: Im Spielstand standen alle vier Wellen-Divisionen auf der Standard-Vorlage. Vermutlich hat die KI sie umgestellt, denn die Vorlagen waren nicht gesperrt. Die Kämpfe am Tor liefen bis zum Ende des Laufs 36 Tage weiter.
- Die Vorlagen des Mods sind mit `is_locked = yes` gesperrt. **Ob das die Umstellung verhindert, ist nicht getestet.** Alternative: `create_unit` mit einer `id` und `delete_unit` mit derselben `id`, ebenfalls ungetestet.

## Bonus gegen einen Tag

Je 60 Tage Großangriff der Titanen auf vier Tore. Verluste an Tag 60:

| Modifier | Menschen | Titanen | Gefallene Tore |
|---|---|---|---|
| keiner (zwei Läufe) | 750 / 750 | 13.000 / 13.000 | 0 |
| Menschen: `army_attack_factor` und `army_defence_factor` +300 % | 250 | 44.000 | 0 |
| Menschen: `attack_bonus_against` und `defense_bonus_against` TTN +300 % (drei Läufe) | 750 bis 1.000 | 12.750 bis 13.250 | 0 |
| dasselbe mit +40 % | 750 | 13.250 | 0 |
| Menschen: `army_*_factor` +300 % innerhalb von `targeted_modifier` (zwei Läufe) | 750 | 12.500 / 13.000 | 0 |
| Titanen: `army_attack_factor` und `army_defence_factor` -50 % | 250 | 14.500 | 0 |
| Titanen: `army_attack_factor` +300 % | 5.750 | 12.000 | 2 |
| Titanen: `attack_bonus_against` HUM +300 % | 6.000 | 10.000 | 2 |

- Für den Verteidiger blieb jede Form des Targeted Modifiers im Bereich der Läufe ohne Modifier. Ob der Geist vor oder nach Kriegsbeginn kam, war egal. Die Ursache ist unbekannt.
- Für den Angreifer wirkt `attack_bonus_against` etwa so stark wie der normale Faktor (ein Lauf). Dass er gegen andere Länder nicht wirkt, ist nicht eigens getestet.

**Ersatz:** Der Wert kommt als normaler Modifier auf den Titanen-Tag, zum Beispiel ein Malus auf Angriff und Verteidigung. Die Titanen kämpfen nur gegen Paradis, also wirkt er genau in diesen Kämpfen und nicht gegen Marley. Das ist mit -50 % getestet. Die Wirkung war deutlich bei den eigenen Verlusten und schwach bei denen der Titanen. Für Paradis als Angreifer bleibt `attack_bonus_against` möglich.

## Mauern

- In drei Angriffsläufen fiel jede innere Provinz erst, nachdem eine angrenzende Provinz schon in der Hand der Titanen war. Nichts übersprang die Mauer.
- In 14 der Läufe mit täglicher Zählung stand nie eine Division in einem Mauer-State.
- Die Kontrolle über Mauerprovinzen wechselt mit den Nachbarprovinzen. Scripts dürfen daraus keinen Durchbruch ableiten.
- `error.log` meldete nichts zu den Mauer- und Tor-States.
- Für `impassable` fand sich kein Effekt, der es im laufenden Spiel ändert. Ein Durchbruch läuft deshalb immer über das Tor.

### Marsch vom Südhafen nach Mitras

Eine Titanen-Division startete am Südhafen, die Menschen hatten keine Truppen. Shiganshina fiel an Tag 7, die Provinz dahinter an Tag 97 und Mitras an Tag 236. Die KI stand rund 90 Tage im Tor. Ab etwa Tag 95 hatte sie weitere Divisionen, es muss also nicht dieselbe gewesen sein, die ankam. Der Weg ist frei, das Tempo sagt nur etwas über die KI. Ein einzelner Marschbefehl ist nicht getestet.

## Durchbruch per Event

```
1084 = {	# gate state
	set_building_level = {
		type = bunker
		level = 0
		province = { id = 13443 }
	}
}
543 = {	# state behind the wall
	create_unit = {
		division = "name = \"Breach Titans\" division_template = \"Titan Horde\" start_experience_factor = 0.3 start_equipment_factor = 1.0"
		prioritize_location = 13421
		allow_spawning_on_enemy_provs = yes
		count = 2
		owner = TTN
	}
}
```

- Die IDs stammen aus dem Prototyp. Danach war die Festung weg, die anderen drei blieben, und zwei Divisionen standen hinter der Mauer.
- Zwei Divisionen genügten nicht, um das Tor zu Fall zu bringen. Es hielt weitere 60 Tage.
- Nur die Festung zu entfernen löste keinen Angriff aus, solange die passive Strategie lief.

## Folgen für andere Issues

| Issue | Änderung |
|---|---|
| #18 | Keine Kampfwerte auf `targeted_modifier` für verteidigende Einheiten aufbauen. Wellen-Vorlagen anders aufbauen als stehende |
| #21 | Passive Strategie wie oben, leeres Ausrüstungslager oder Obergrenze, Frieden nach Kapitulation verhindern |
| #24 | Einheiten mit der Vorwarnung anfordern und erzeugen, Welle aktiv beenden. Erster Test: Löschen nach mehreren Wochen, mit gesperrter Vorlage oder `id` |
| MVP-41 | Bonus gegen den Titanen-Tag gilt nur für Angriffe. Für die Verteidigung den Malus auf TTN verwenden |

## Werkzeuge

- Startparameter für einen Lauf ohne Klicks: `-debug -hands_off -start_speed=4`. 240 Tage dauern rund drei Minuten.
- Der Effekt `log` schreibt nach `game.log`.
