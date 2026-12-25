# <Titel der Event-Kette>

<!-- Kopieren nach docs/events/<namespace>.md und vor dem Code ausfüllen. Texte selbst schreiben, nichts aus Manga, Anime oder Wiki übernehmen. -->

- **Issue:** #
- **Namespace:** `aot_<thema>` (in `docs/TAGS.md` eingetragen)
- **Zeitraum im Spiel:** z. B. Januar 1936 (Anzeige 845)
- **Status:** Entwurf / vom Maintainer gelesen / umgesetzt

## Zweck

<!-- 1–3 Sätze: Was soll der Spieler erleben oder entscheiden? -->

## Ablauf

<!-- Reihenfolge der Events, mit Wartezeiten. Beispiel:
1. aot_<thema>.1 am Tag 3
2. Option A: nach 5 Tagen aot_<thema>.2. Option B: Kette endet. -->

## Event `aot_<thema>.1`

- **Art:** country_event / news_event / state_event, sichtbar oder `hidden = yes`
- **Empfänger:** PDS
- **Auslöser:** <!-- on_action, Fokus, Decision oder anderes Event. Kein mean_time_to_happen ohne Grund. -->
- **Bedingungen:** <!-- Flags, Variablen, Datum. Was passiert, wenn sie nicht erfüllt sind? -->
- **Sofort-Effekte:** <!-- immediate, sonst „keine“ -->
- **Bild:** <!-- vorhandenes Vanilla-Bild oder eigenes Asset -->

| Loc-Key | Englisch | Deutsch |
|---|---|---|
| `aot_<thema>.1.t` | | |
| `aot_<thema>.1.d` | | |
| `aot_<thema>.1.a` | | |
| `aot_<thema>.1.b` | | |

| Option | Effekte | Folge-Event | KI-Gewicht |
|---|---|---|---|
| a | | | |
| b | | | |

<!-- Abschnitt für jedes weitere Event kopieren. -->

## Flags und Variablen

<!-- Alles hier muss auch in docs/STATE.md stehen, wenn ein anderes Feature es nutzt. -->

| Name | Gelesen / geschrieben | Wirkung |
|---|---|---|

## DLC

<!-- „Kein DLC“ oder: welcher Block, welcher Fallback ohne DLC. -->

## Spieltest

<!-- Debug-Event aus dem Nummernkreis in docs/TAGS.md, dazu je Option das erwartete Ergebnis. -->

## Offene Punkte

<!-- Ungeprüfte Lore, unsichere Syntax, Zahlen ohne Spieltest. -->
