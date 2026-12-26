# Changelog

## [Unreleased]
- Repo-Grundgerüst, Checks und CI
- Drei Länder: Paradis, Marley (zum Start „Unknown Lands“) und Titanen
- Die ganze Welt außer Paradis gehört Marley, erzeugt aus einer Tabelle
- Marley ist stillgelegt: kein Krieg, keine Forschung, keine Produktion, kein Handel
- Kartengenerator für Paradis, Teil A: Provinzen, Mauern und Vorschaubild
- Paradis steht als echte Karte im Spiel: 31 States, drei unpassierbare Mauern, 12 Districts mit Festung, Siegpunkte und Bahnlinien. Die Titanen besitzen das Land außerhalb der Mauern
- Paradis hat Fabriken und Rohstoffe. Eisen ist knapp, und mit Wall Maria geht ein Viertel der Industrie verloren
- Einheiten: ODM-Infanterie mit eigener Ausrüstung, drei Titanen-Typen, Vorlagen für Paradis und Titanen. Infanterie, Kavallerie und Panzerabwehr heißen jetzt Garrison, Scout Cavalry und Cannons
- Titanen: Krieg mit Paradis ab dem ersten Tag, 12 stehende Divisionen, monatlicher Nachschub, eine KI, die nur während einer Welle angreift. Weder Paradis noch die Titanen können kapitulieren
- Höhen, Texturen, Flüsse und Bäume passen zur vergrößerten Insel, die Berge im Norden tragen Schnee
- Technischer Vorabtest zu Titanen-KI, Mauern und Boni: docs/spikes/titans.md
- Checks melden erfundene Script-Befehle und `has_dlc` ohne `else`
- Entscheidungen mit Bezug zur echten Welt sind gesperrt (Kanäle, formbare Nationen, Rohstoffsuche und andere)
- KI-Strategien und Ereignis-Auslöser der vanilla-Länder sind abgeschaltet
- Kadettenkorps: Vier Jahrgänge schließen bis Oktober 1937 ab, der Spieler verteilt sie auf Aufklärungstrupp, Mauergarnison und Militärpolizei
- Mauern: Integrität von 0 bis 100 je Mauer, Reparatur per Entscheidung, monatliche Pflege durch die Mauergarnison, Durchbruch mit Verlust des Rings und Flüchtlingen
- Tuning: Im Infanterie-Reiter der Forschung verteilt der Spieler Punkte der ODM-Ausrüstung auf Blades, Nape Strike, Gas und Formation
- Startarmee für Paradis: acht Garrison-Divisionen an den Toren von Wall Rose, zwei ODM-Divisionen als Reserve, Produktion ab Tag 1
- Start-Mali für Paradis in Stufen, die Fokusse abbauen. Panzer, Marine, Luftwaffe, vanilla-Special-Forces und Bahnbau sind gesperrt
- Titanen-Druck je Tor von Wall Rose senkt Industrie und Rekruten. Fünf Angriffswellen bis August 1937, jede mit 14 Tagen Vorwarnung, einem Ziel-Tor und höchstens 30 Tagen Dauer
- Fokusbaum für Paradis mit dem ersten Ast „Defense“: neun Fokusse zu Mauern, Garnison und Flüchtlingen bauen alle Start-Mali ab, einer bringt die dritte ODM-Division
- Gescheiterte Rückeroberung von Wall Maria im Frühjahr 1937: Der Spieler entscheidet, wie viele Flüchtlinge gehen, und tauscht damit Menschen gegen eine mildere Hungersnot
- Flüchtlinge bringen zuerst Rekruten und danach Hunger. Die Hungersnot hat drei Stufen, dagegen helfen Ernte, Fokusse und die Entscheidung „Aid the Refugees“. Zehn Zufallsevents zu Mauerkult, Hungersnot und Adel, keines zweimal in einem Jahr
- Schlacht um Trost: Im November 1937 bricht das Tor, und die sechste Welle greift an. Wer 30 Tage hält, versiegelt es wieder, danach zieht ein Event Bilanz über die ersten zwei Jahre
- Titanen, die nach einer Welle in einem District stehen bleiben, blockieren die nächsten Wellen nicht mehr. Auf offenem Land verteidigen sie sich doppelt so stark. Wer die Hungersnot bis Februar 1937 verhindert, startet in die Rückeroberung eine Stufe milder
- Alle Balance-Werte mit Fundstelle: docs/BALANCE.md
