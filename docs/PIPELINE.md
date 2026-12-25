# Entwicklungs-Pipeline mit Claude Projects

## Rollen

| Wer | Macht was |
|---|---|
| **Maintainer** | Entscheidet Design, priorisiert Issues, macht Spieltests, **mergt** |
| **Koordinator** (Claude, Projekt-Chat) | Zerlegt GDD in Issues, startet Threads, behält Überblick und Abhängigkeiten |
| **Thread** (Claude, ein Thread pro Issue) | Setzt ein Issue um: Branch, Code, Checks, Draft-PR, CI-Fixes |

## Ablauf eines Features

```
GDD-Abschnitt ──► Issue (Akzeptanzkriterien + Spieltest-Anweisung)
                    │
                    ▼
        Koordinator startet Thread „<Verb> <Feature>“
                    │
                    ▼
Thread: Branch feat/<nr>-<kurz> → Umsetzung → check_mod.py lokal
                    │
                    ▼
        Draft-PR (Vorlage ausgefüllt) → CI läuft
                    │  rot: Thread fixt selbst
                    ▼  grün
   Thread setzt PR auf „Ready“ + Label needs-playtest (falls Gameplay)
                    │
                    ▼
     Maintainer: Spieltest (docs/TESTING.md, ~5 min) → Kommentar
                    │  Fehler: Thread fixt, zurück zur CI
                    ▼  OK
             Maintainer mergt (Squash) → Thread wird geschlossen
```

## Regeln für parallele Threads

- **Ein Thread fasst nur die Dateien seines Features an.** Gemeinsame Dateien (z. B. `common/scripted_effects/aot_shared_effects.txt`, Länder-Tags, `on_actions`) haben einen „Besitzer“-Thread; andere Threads beantragen Änderungen über den Koordinator.
- Höchstens **3 Threads gleichzeitig**, sonst stauen sich die Spieltests beim Maintainer.
- Jeder Thread rebased vor „Ready“ auf `main`.
- Neue Länder-Tags und Namespaces erst in `docs/TAGS.md` eintragen (eigener kleiner PR), dann benutzen. Das verhindert ID-Kollisionen zwischen Threads.

## Issues

Issue-Vorlage „Feature“ (`.github/ISSUE_TEMPLATE/feature.yml`) erzwingt:
- Bezug zum GDD-Abschnitt
- Akzeptanzkriterien (prüfbar)
- DLC-Bezug (braucht Fallback?)
- Spieltest-Anweisung

Labels: `feature`, `bug`, `content`, `art`, `needs-playtest`, `blocked`, `good-first-thread`.

## Branching

- `main`: immer startbar. Änderungen nur per PR mit grüner CI.
- Arbeits-Branches: `feat/…`, `fix/…`, `docs/…`, `chore/…`, `art/…`.
- Merge per **Squash**, Branch danach löschen.
- Kein `develop`-Branch: bei einem Solo-Projekt mit kleinen PRs bringt er nur Overhead.

## Releases

- Versionierung `MAJOR.MINOR.PATCH` (SemVer-ähnlich). Vor 1.0 bricht jedes MINOR Savegames.
- Pre-Releases mit Suffix: `v0.3.0-alpha.1`.
- Ablauf:
  1. Release-Spieltest (TESTING.md) auf `main`.
  2. `CHANGELOG.md` aktualisieren.
  3. Tag setzen: `git tag v0.3.0 && git push origin v0.3.0`.
  4. CI (`release.yml`) prüft, baut `dist/aot_mod-0.3.0.zip` und legt ein GitHub-Release an.
  5. Upload auf Steam Workshop / Paradox Mods manuell über den Launcher.
- Nach jedem HoI4-Patch: `supported_version` in `descriptor.mod` prüfen, Release-Spieltest wiederholen.

## Was Claude nicht kann (bewusst)

- HoI4 starten oder Screenshots aus dem Spiel machen.
- Mergen oder Releases taggen. Das bleibt beim Maintainer.
- Echte Balance beurteilen: Claude kann Zahlen plausibilisieren, aber Balance entsteht erst im Spieltest.
