# Überschriebene vanilla-Dateien

| Datei | Grund | vanilla-Version |
|---|---|---|
| `common/national_focus/` (81 leere Dateien) | Kein Länder-Fokusbaum mehr (#6) | 1.20.2.1 |
| `common/decisions/` (84 leere Dateien) | Keine Länder-Entscheidungen mehr (#6) | 1.20.2.1 |
| `common/decisions/categories/` (ganzer Ordner, `replace_path`) | Eigene Liste der Kategorien, siehe unten (#6) | 1.20.2.1 |

## Abgeschaltete vanilla-Inhalte

Zwei Methoden:

- **Leere Dateien:** Der Mod legt eine Datei mit demselben Namen an, die nur einen Kommentar enthält. HoI4 lädt dann diese statt der vanilla-Datei. Gilt für Ordner, in denen Generisches bleiben soll. So müssen keine Spieldateien von Paradox ins Repo. Angelegt werden sie von `tools/stub_vanilla.py`, dort steht auch die Liste der Dateien, die bleiben.
- **`replace_path`:** Der ganze vanilla-Ordner fällt weg. Gilt, wenn daraus nichts gebraucht wird.

Nach jedem HoI4-Patch `python tools/stub_vanilla.py "<HoI4-Ordner>"` ausführen. Neue Länderdateien von Paradox werden dabei gemeldet und abgeschaltet.

### Fokusbäume und Entscheidungen (#6)

| Bereich | Bleibt | Weg |
|---|---|---|
| Fokusbäume | `generic.txt` (generischer Baum für jedes Land ohne eigenen), `00_titlebar_styles.txt` | alle Länder- und geteilten Bäume |
| Dauerfokusse | alle, sie sind generisch | nichts |
| Entscheidungen | Propaganda, Kriegsmaßnahmen, politische Aktionen, Wirtschaft, Ideologie-Wechsel, Krisen, Demobilisierung, Exilregierungen, Einfluss auf Subjects | alle Länderdateien, Rohstoffsuche (hätte Paradis den vanilla-Gummi auf Madagaskar angeboten), Flottenverträge, Formables, Agenten-Anwerbung nach Kontinenten, ausländische Rüstungsfirmen, Debug-Liste |
| Kategorien | nur die für die Entscheidungen oben | alle anderen |
| Gesetze | alle, sie liegen in `common/ideas/` und sind nicht betroffen | nichts |

`_generic_decisions.txt` bleibt vanilla, enthält aber auch Suez- und Panamakanal, Burmastraße und Schiffskäufe bei vanilla-Ländern. Deren Kategorien sind in `aot_decision_categories.txt` mit `always = no` gesperrt.
