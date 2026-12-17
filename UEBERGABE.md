# Übergabe an einen neuen Chat – my-github-blueprint

Stand: **2026-12-17 (02:45)** – letzte finale Version 0.12.0, laufender Meilenstein 0.13.0 mit Vorabversion
0.13.0-beta.6 (#163, #165–#169 im Beta-Test). Am Ende jedes Chats bzw. Threads nachführen, in dem alles
erledigt ist; danach wird er geschlossen.

## Start nächster Chat

**Zuerst lesen:** [README.md](README.md) → dieser Abschnitt → [CHANGELOG.md](CHANGELOG.md) (Abschnitt
«Unveröffentlicht») → [CHECKLISTE.md](CHECKLISTE.md).

**Stand Code und CI**

- Version in `.github/blueprint/VERSION`; Projekte erhalten neue Stände über den wöchentlichen Update-PR
  («Blueprint aktualisieren»).
- Prüfen: `python3 -m unittest discover -s .github/blueprint/tests`, `python3 .github/blueprint/manifest.py --pruefen`,
  `python3 .github/blueprint/release.py check`, Prettier 3.8.1 auf geänderten Markdown- und YAML-Dateien.

**Offene Issues und ihr Status**

| Issue | Meilenstein | Status         | Inhalt                                                                  |
| ----- | ----------- | -------------- | ----------------------------------------------------------------------- |
| #163  | 0.13.0      | `_3 Beta-Test` | Abschluss eines Chats/Threads: Übergabe nachführen, dann schliessen     |
| #168  | 0.13.0      | `_3 Beta-Test` | Kein neues `BLUEPRINT_ADMIN_TOKEN` verlangen, wenn das Secret da ist    |
| #169  | 0.13.0      | `_3 Beta-Test` | Pages-Unterseite «Repository-Einstellungen» mit Ausnahmen, Abweichungen |
| #165  | 0.13.0      | `_3 Beta-Test` | Workflows als Referenz (`workflows_als = "referenz"`), erst ein Repo    |
| #166  | 0.13.0      | `_3 Beta-Test` | `[container]`: signierte Images, Basis-Image; Glossary/Registry stellen |
| #167  | 0.13.0      | `_3 Beta-Test` | AGENTS-Block kürzer, Skill `github-ablauf`, Architektur-Regel, Skills   |
| #82   | –           | Workflow       | «Projekte: Übersicht», öffnet und schliesst der Workflow selbst         |

Schliessen erst nach abgehakter Testliste. Finale 0.13.0 nur nach ausdrücklicher Freigabe.

**Testschritte in den Projekten (17.12.2026, im Browser bei GitHub erledigt):**

- #165: EduKSX-Prototyp ist das Testprojekt (`kanal = "beta"`, `workflows_als = "referenz"`, Prototyp #151). Update-PR
  Prototyp #152 auf 0.13.0-beta.7 gemergt: 9 Workflows sind Aufrufe auf den Blueprint-Commit, alle Läufe grün,
  Konformität «Workflows als Referenz auf dem Blueprint-Stand» bestanden. Beide Testpunkte von #165 erfüllt.
- #166: Glossary und Registry haben `[container]` mit `aktiv = false` (Glossary #687, Registry #354). Dockerfiles
  bleiben, bis ein Basis-Image gebaut ist; Umstellung in Glossary #688 und Registry #355 (Port 8080, Benutzer `app`
  statt `www-data`, Volumes, `image.yml` und `container.yml` zusammenführen). Die Testpunkte von #166 sind offen.
- #167: In allen EduKSX-Repos `architektur_repo = "MarkusKeller8200/EduKSX-Architektur"` und
  `skills_quelle = "MarkusKeller8200/EduKSX-Registry"` (Architektur ohne `architektur_repo`, Registry ohne
  `skills_quelle`). Wirkt erst mit finaler 0.13.0, ausser in Prototyp. Befunde: Im ersten Update-PR fehlte das Token
  für die Skills (altes `aktualisieren.py` im Projekt gibt `BLUEPRINT_SKILLS_TOKEN` noch nicht weiter); die Registry
  hat nur Skills mit den Namen der Blueprint-Skills, die übersprungen werden – gemeinsame Skills kommen so keine an.
- Vorbestehend rot: Glossary «ci» auf main.

**Arbeitsregeln**

- Jede Änderung hat ein Issue; PRs mit `Refs #n`; nach dem Merge Issue auf `_3 Beta-Test`.
- Änderungen, die in Projekte kommen, bekommen eine Version (Vorabversion `X.Y.Z-beta.N`, final nur mit Freigabe).
  Reine Doku des Blueprints (Webseite, README, CHECKLISTE.md, diese Datei) braucht keine Version.
- Leerer Meilenstein darf released werden; Tags und Releases legt `release.yml` an, nie von Hand.
- Webseite aus `.github/blueprint-site` (`site_bauen.py`); bei neuen Funktionen die Karte «Neu seit …» nachführen,
  bei geändertem Ablauf die KI-Anweisungen (`ki-anweisungen.html`).

## Entscheide

- Entscheid 2026-12-17: Die Issues aus dem Meilenstein «Referenz statt Kopie» (#165–#167) gehören in 0.13.0 und
  sind umgesetzt. Workflows als Referenz bleiben freiwillig (Standard «kopie»); `pruefungen.yml` und
  `blueprint-aktualisieren.yml` bleiben Kopien. Konzept «ein Image je Modul» bleibt, gemeinsam ist das Basis-Image.
- Entscheid 2026-12-17: Jedes Projekt mit Pages zeigt `einstellungen.html` mit allen Details, auch private
  Repositorys (die Seite ist öffentlich). Bewusste Ausnahmen mit Begründung in `[konformitaet] abweichungen`;
  abschalten mit `[pages] einstellungen = false` (#169).

- Entscheid 2026-12-17: Das Token `BLUEPRINT_ADMIN_TOKEN` entsteht nur einmal und gilt für mehrere Repositorys; beim
  Einrichten fehlt höchstens das Secret im neuen Repository (#168).
- Entscheid 2026-12-16: Ist in einem Chat oder Thread alles erledigt, führt die KI die Übergabedatei nach (Stand,
  offene Punkte, Entscheide) und schliesst ihn danach (#163).
- Entscheid 2026-12-16: Einstellungen ohne API setzt die KI auf Rückfrage im eingebauten Browser (#159).
