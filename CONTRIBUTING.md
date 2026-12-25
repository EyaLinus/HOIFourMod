# Contributing

## Grundregeln

1. **Nie vanilla-Dateien komplett überschreiben**, wenn es auch additiv geht. Überschriebene vanilla-Dateien kosten Kompatibilität mit jedem Patch. Wenn es nötig ist: in `docs/OVERRIDES.md` eintragen, mit Grund und vanilla-Version.
2. **Ohne DLC spielbar.** Jeder DLC-Inhalt steht hinter `has_dlc = "<Name>"` und hat einen gleichwertigen Fallback (`else = { ... }`). Fokusbäume, Mechaniken oder GFX aus DLCs nie ungeprüft voraussetzen.
3. **Ein PR = ein Thema.** Klein halten, damit Review und Spieltest machbar bleiben.
4. **Checks müssen grün sein** (`python tools/check_mod.py`), bevor ein PR auf Review geht.
5. **Nichts Persönliches ins Repo.** Es ist öffentlich: keine Namen, E-Mails, PC-Pfade oder privaten Links. Für Commits die `noreply`-Adresse von GitHub verwenden.

## Namenskonventionen

Präfix: `aot` (in `tools/check_mod.py` als `MOD_PREFIX` hinterlegt).

| Was | Muster | Beispiel |
|---|---|---|
| Event-Namespace | `aot_<thema>` | `aot_intro` |
| Event-ID | `<namespace>.<nr>` | `aot_intro.12` |
| Event-Loc | `<id>.t`, `.d`, `.a/.b/...` | `aot_intro.12.t` |
| Fokus-ID | `aot_<land>_<name>` | `aot_ger_rebuild_army` |
| Idee / Spirit | `aot_<name>_idea` | `aot_war_economy_idea` |
| Flags / Variablen | `aot_<name>` | `aot_capital_lost` |
| Scripted Effect/Trigger | `aot_<verb>_<objekt>` | `aot_spawn_rebels` |
| Dateien | `aot_<thema>_<art>.txt` | `aot_intro_events.txt` |

Länder-Tags sind dreistellig und dürfen vanilla-Tags nicht doppeln (Liste in `docs/TAGS.md` pflegen).

## Formatierung

- Script: Tabs, UTF-8 ohne BOM, CRLF (regelt `.editorconfig` und `.gitattributes`).
- Lokalisierung: UTF-8 **mit BOM**, erste Zeile `l_english:`, Einträge mit genau einem Leerzeichen eingerückt: ` key:0 "Text"`.
- Jede neue Loc-Zeile auf Englisch (Pflicht) und Deutsch (Warnung, wenn sie fehlt).
- Kommentare auf Deutsch oder Englisch, aber kurz und dort, wo das *Warum* nicht offensichtlich ist.

## Performance

- Keine `every_country`/`every_state`-Schleifen in täglichen Pulses (`on_daily`), wenn es ein Event-Trigger oder monatlicher Pulse auch tut.
- `mean_time_to_happen`-Events sparsam; lieber `is_triggered_only` und gezielt feuern.
- Bei großen Änderungen einen Observe-Lauf bis 1940 machen und die Spielgeschwindigkeit notieren (siehe TESTING.md).

## Commits und PRs

- Commit-Messages im Imperativ, z. B. `Add wall breach event chain`.
- PR-Vorlage ausfüllen, insbesondere „Spieltest nötig?“ und „DLC-Fallback geprüft?“.
- Assets: Quelle und Lizenz in `docs/ASSET_CREDITS.md` eintragen, sonst wird nicht gemergt.
