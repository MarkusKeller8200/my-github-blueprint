# Übergabe an einen neuen Chat – my-github-blueprint

Stand: **2026-12-20 (14:45)** – finale Version 0.15.0 «CI sparsam und Abschlussregeln» (Freigabe Markus 20.12.):
#198, #199, #201–#203, #207, #208, #210 und #211 getestet, abgehakt und geschlossen. Nach dem Release legt
`release.yml` den nächsten Meilenstein an; dessen Titel braucht einen Kurztext (M2).
Am Ende jedes Chats bzw. Threads nachführen, in dem alles erledigt ist; danach wird er geschlossen.

## Version 0.17.0 (in Arbeit)

Vorabversionen 0.17.0-beta.1 bis beta.5; die Projekte erhalten die Korrekturen mit der finalen 0.17.0 (Kanal «stabil»).

| Punkt                                                                                                                                                               | Status   |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #237 «Einstellungen anwenden»: beim API-Limit bis 5 Minuten warten, sonst Grund, Zeitpunkt und Nachholen nennen; ohne geänderte Einstellung keine Abfrage           | Im Test  |
| #238 Gemeinsame Skills nennen das eigene Projekt; auch die Projektwerte im Datenschutz-Skill stammen aus dem eigenen Projekt                                        | Im Test  |
| #242 «Projekte-Übersicht»: je Datei eine Abfrage, Meldungen 10 Minuten bündeln                                                                                      | Im Test  |
| #246 Einheitlicher Einstieg `docker/lokal.sh` (Vorlage, Vertrag, Hinweis der Konformität); Pilot im Glossary als eigenes Issue                                      | Im Test  |
| #247 Wächter für den Entwicklungsrechner (`waechter/`): baut `main` bzw. PRs mit Label `dev-pc` lokal, sichert die Daten von `main`                                 | Im Test  |
| #247 Wächter auf dem Rechner eingerichtet, Glossary, Registry und UI angeschlossen; Wechsel auf einen PR und zurück erprobt                                         | Erledigt |
| #247 Letzter Testpunkt: Der Wächter läuft nach einem Neustart des Rechners von selbst                                                                               | Offen    |
| #233 Geschützte Pfade: Auslöser über `workflow_run`, weil GitHub `pull_request_target` in öffentlichen Repositorys seit dem 2.12.2026 blockiert; Vorgabe bleibt aus | Im Test  |
| #240 Pages: Hochladen und Veröffentlichen als zwei Jobs                                                                                                             | Im Test  |
| #241 Dependabot nennt den Unterordner der Paketdatei                                                                                                                | Im Test  |
| #244 Meilensteine je Modul («Escola-API 1.20.0») gelten als Versions-Meilenstein                                                                                    | Im Test  |
| #245 Baustein `.github/actions/composer` (Wiederholung bei HTTP 429), aus EduKSX-Core                                                                               | Im Test  |
| Ident (EduKSX-Ident#222) und Connectors (EduKSX-Connectors#346) erhalten den Einstieg, danach im Wächter eintragen (beide `triage`)                                 | Offen    |
| Übernommene Skills in Architektur, Connectors, Core, Glossary, Ident und UI korrigieren: kommt mit dem Update-PR auf 0.17.0, nichts von Hand                        | Offen    |

- Befund zu #237: Ein Lauf braucht rund 20 Abfragen, das Limit liegt bei mindestens 5000 je Stunde und Konto. Die neun Läufe allein
  erklären das erreichte Limit nicht; es zählt alles mit, was über dasselbe Konto läuft, auch die Arbeit der
  Agenten. Projekte darum weiterhin nacheinander aktualisieren.

## Version 0.16.0 (22.12.2026)

| Punkt                                                                                                                                                                                                                                                                                               | Status   |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #217, #219–#223, #227, #230 getestet und geschlossen, finale Version freigegeben                                                                                                                                                                                                                    | Erledigt |
| Update auf 0.16.0 in markussxch                                                                                                                                                                                                                                                                     | Erledigt |
| Update auf 0.16.0 in Architektur, Connectors, Connectors-Client, Core, Glossary, Ident, Operation, Registry, UI (je Repository ein Thread). Bei Konflikt in `docs/GITHUB-ABLAUF.md` zuerst prüfen, ob die Datei eigene Texte enthält; sonst löschen und `apply.py --aktualisieren` erneut ausführen | Erledigt |
| Bestätigung der geschützten Pfade einschalten und erproben (#233, `triage`); vorher beheben: Der Workflow startet bei Pull Requests nicht (`startup_failure`)                                                                                                                                       | Offen    |

## Nachtrag 22.12.2026 – KI-Regeln und geschützte Pfade (#219)

Vorabversion 0.16.0-beta.3. Plan mit Status je Punkt: [`docs/plan/PLAN-219-KI-REGELN.md`](docs/plan/PLAN-219-KI-REGELN.md).

- Bestätigung der geschützten Pfade ist gebaut, aber ab Werk **aus** (Wunsch Markus 22.12.: Mehraufwand). Einschalten je
  Repository mit `[geschuetzte_pfade] aktiv = true`; Entscheid und Erprobung in #233 (`triage`). Status: Offen.
- Regeln in `AGENTS.md`, Workflow «geschuetzte-pfade», Ruleset, zwei Konformitätsprüfungen. Status: Erledigt (Bestätigung aus, #233).
- Update in einem Projekt ausprobieren (Core, Registry). Status: Erledigt.
- Nur falls eingeschaltet: Ruleset im Blueprint selbst anlegen (`apply.py --config .github/blueprint-repo.toml --nur-github`, nur nach Freigabe),
  sobald die Bestätigung einmal echt funktioniert hat. Status: Offen.
- Connectors im Claude-Konto einmal von Hand gegen KW8 durchsehen (Markus, 22.12.). Status: Erledigt.

## Nachtrag 22.12.2026 – Drei Fehler für 0.16.0 (#220, #221, #222)

Vorabversion 0.16.0-beta.2; die Projekte erhalten die Korrekturen mit der finalen 0.16.0 (Kanal «stabil»).

| Issue | Inhalt                                                                                                                                                                                                | Status   |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #222  | `test-ausrollen.yml` mit eigener Kennung. Beleg: Glossary ruft denselben Server mit Kennung auf (HTTP 200, 20.12.), Registry seit dem Baustein ohne (403). Nach dem Update in Registry am 22.12. grün | Erledigt |
| #220  | Angehobene Action ist keine Anpassung mehr. Probelauf mit dem Stand vor dem Update auf 0.15.0: kein Konflikt bei `codeql-erweitert.yml` in Architektur, Connectors, Glossary, Ident, Registry         | Erledigt |
| #220  | Eintrag `codeql-erweitert.yml` in `eigene_dateien` entfernen (Architektur, Connectors, Glossary), zusammen mit dem Update auf 0.16.0; Core und Registry erledigt                                      | Erledigt |
| #221  | «docs» und Wurzelordner werden nie veröffentlicht, alte Vorgabe wird umgestellt, begründete Ausnahme                                                                                                  | Erledigt |

- #223 (0.16.0-beta.4): Renovate entfernt; am 22.12. nennt kein Projekt mehr Pakete in `[renovate]`, die
  Renovate-App ist deinstalliert. Status: Erledigt.
- #227 (0.16.0-beta.6): `[dependabot] eigene_pakete` für Pakete ohne Wartezeit und als eigener Pull Request. Ident, Glossary
  und Registry haben dieselben Einträge von Hand; ihre angepasste `dependabot.yml` bleibt stehen. Status: Erledigt.

## Nachtrag 22.12.2026 – Ablauf-Doku beim Update (#217)

- Ursache: Vorlagen entstanden nur beim ersten Anwenden, Updates meldeten Abweichungen bloss als Hinweis. Behoben für
  `docs/GITHUB-ABLAUF.md` und den Skill `github-ablauf` in 0.16.0-beta.1, geprüft in Architektur. Status: Erledigt.
- Die Projekte erhalten die Korrektur mit der finalen Version 0.16.0. Probelauf vom 22.12.: Die Datei
  wird ersetzt in Architektur, Ident und UI; Konflikt wegen eigener Projekttexte in Connectors, Connectors-Client,
  Core, Glossary, Registry, Operation und markussxch. Core und Registry sind zusammengeführt; in markussxch
  war es nur eine alte Fassung der Vorlage. Status: Offen.

## Nachtrag 20.12.2026 – Version 0.15.0

- Inhalt (alle Status: Erledigt): CI sparsam Stufe 1–3 (#201–#203), Auflagen-Register und «vermarkten» (#199),
  Sitemap-Prüfung (#198), Abschlussregeln M1–M10, I1–I4, T1–T5 (#210, Entscheide in
  `docs/entscheide/ENTSCHEIDE-ABSCHLUSSREGELN-2026-12.md`), automatische Prüfung A1–A6 (#211), Release-Regel nur
  offene Beta-Issues (#207), Eilweg Sicherheitsupdates mit `abhaengigkeiten-pruefen.yml` (#208).
- Einmalig am 20.12. erledigt: 160 alte Status-Labels auf geschlossenen Issues in 9 EduKSX-Repos entfernt
  (`issue_status.py --bereinigen --ausfuehren`). Status: Erledigt.
- Nach dem Update-PR meldet «Konformität prüfen» offene Release-Meilensteine ohne Kurztext als nicht bestanden; in den
  Projekten die Meilensteine umbenennen. Status: Offen.
- Ohne Pull Request liegen noch die Branches `claude/project-thread-8uzg91`, `-gfj3iq`, `-vlbuym` mit nicht gemergten
  Commits (M9: nur nach Rückfrage löschen). Status: Offen.
- #208 «in einem Modul erprobt» wirkt erst mit dem Update-PR in Registry bzw. Glossary. Status: Offen.

## Nachtrag 17.12.2026 (19:00) – Version 0.14.0

- Inhalt (alle Status: Erledigt): #187 `issue-status.yml` führt Status-Labels nach Pull Requests nach (`Refs #n`
  geöffnet: `_1 bereit` → `_2 in Arbeit`; gemergt: `_2 in Arbeit` → `_3 Beta-Test`; `Teil von #n` bleibt; `triage`
  und Forks unberührt). #185 gemeinsame Skills nur bei gleichnamigem Blueprint-Skill im Projekt übersprungen. #188
  Pakete über npm. #190 `release.py` zählt offene Issues im Meilenstein selbst. #191 `release.py set` führt
  package-lock.json nach. #192 `ordner` je Paket. #193 `[[variablen]]` nachführen, geheime Namen abgelehnt. #194
  Konformität: Jobs ohne `timeout-minutes`. #195 nur gelesener Abschnitt, peerDependencies bleiben.
- Markus nahm #185, #188 und #190–#195 zusätzlich in 0.14.0 auf, damit nicht gleich wieder eine Version nötig ist.
  Wunsch: Nach erledigter Arbeit Issues immer selbst auf `_3 Beta-Test` stellen. Status: Erledigt.
- Erster echter Lauf der Label-Wechsel aus #187 beim nächsten PR mit `Refs #n` beobachten. Status: Offen.
- EduKSX-Registry PR 374 und EduKSX-Glossary PR 710 warten auf den Update-PR mit 0.14.0 (#188). Status: Offen.

## Nachtrag 18.12.2026 – CI sparsam, Stufe 1 (#201)

- Messung und Sparplan: `CI-VERBRAUCH.md` (PR #200). Entscheid Markus 18.12.: «Sparen auf GitHub, in Stufen»;
  Stufe 1 #201 (Blueprint), Stufe 2 #202 (Pilot Registry und Core), Stufe 3 #203 (übrige Repos, Ident, Operation).
- 0.15.0-beta.1: Entwürfe prüfen schnell, CodeQL nur bei Code, Baustein `nur-doku` mit `voll`, Konformitäts-Hinweis
  zu Push und `concurrency`. Status: Im Test (Testliste in #201).

## Nachtrag 18.12.2026 – CI-Verbrauch (Messung und Sparplan)

- Messung 04.–18.12.2026 über 10 Repos, Vollständiger Bericht im Projektordner (`ci-verbrauch/ci-verbrauch-vorschlag.md`), hier die Kurzfassung. Status: Erledigt.
- Befund: 9 von 10 Repos sind öffentlich, GitHub-Läufe dort ohne Minuten; nur MarKusSX-Operation ist privat (ca. 700
  abgerechnete Min, unter 2000). Gesamt rund 11 900 Min. Teuer: doppelte push+PR-Läufe (~2100 Min), CodeQL (~2100 Min),
  Registry `image` wiederholt `ci`. Status: Erledigt.
- Entscheid Markus 18.12.2026 (Kachel): «Sparen auf GitHub, in Stufen». Reihenfolge: wiederverwendbare Workflows im
  Blueprint, Pilot Registry und Core mit Messung nach 3 Tagen, dann übrige Repos. Lokaler Runner vorerst nicht
  (Fremd-PRs und Deploys dürften nie lokal laufen). Status: Offen.
- Wichtigste Sparhebel (Schätzung 40–55 %): Push nur auf main (~2100 Min), CodeQL nur bei Code, auf main und wöchentlich
  (~1200–1500), Doku-Pfadfilter, Entwürfe nur schnelle Tests, `image` ohne zweites `ci`, concurrency. Ident hat 105
  `startup_failure`. Status: Offen.
- Umsetzung braucht Issues mit `triage` und je eine Version für Änderungen, die in Projekte kommen. Status: In Arbeit
  (#201–#203, siehe Nachtrag oben).

## Start nächster Chat

**Zuerst lesen:** [README.md](README.md) → dieser Abschnitt → [CHANGELOG.md](CHANGELOG.md) (Abschnitt
«Unveröffentlicht») → [CHECKLISTE.md](CHECKLISTE.md).

**Stand Code und CI**

- Version in `.github/blueprint/VERSION`; Projekte erhalten neue Stände über den wöchentlichen Update-PR
  («Blueprint aktualisieren»).
- Prüfen: `python3 -m unittest discover -s .github/blueprint/tests`, `python3 .github/blueprint/manifest.py --pruefen`,
  `python3 .github/blueprint/release.py check`, Prettier 3.8.1 auf geänderten Markdown- und YAML-Dateien.

**Offene Issues und ihr Status**

| Issue | Meilenstein | Status   | Inhalt                                                          |
| ----- | ----------- | -------- | --------------------------------------------------------------- |
| #82   | –           | Workflow | «Projekte: Übersicht», öffnet und schliesst der Workflow selbst |

Schliessen erst nach abgehakter Testliste. Finale Versionen nur nach ausdrücklicher Freigabe.

**Testschritte in den Projekten (17.12.2026, im Browser bei GitHub erledigt):**

- #165: EduKSX-Prototyp ist das Testprojekt (`kanal = "beta"`, `workflows_als = "referenz"`, Prototyp #151). Update-PR
  Prototyp #152 auf 0.13.0-beta.7 gemergt: 9 Workflows sind Aufrufe auf den Blueprint-Commit, alle Läufe grün,
  Konformität «Workflows als Referenz auf dem Blueprint-Stand» bestanden. Beide Testpunkte von #165 erfüllt.
- #166: Glossary und Registry haben `[container]` mit `aktiv = false` (Glossary #687, Registry #354). Dockerfiles
  bleiben, bis ein Basis-Image gebaut ist; Umstellung in Glossary #688 und Registry #355 (Port 8080, Benutzer `app`
  statt `www-data`, Volumes, `image.yml` und `container.yml` zusammenführen). Testpunkte von #166 am 17.12. von Markus freigegeben, Umstellung läuft in den Projekten.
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

- Entscheid 2026-12-25 (Kacheln, #247): Wächter auf dem Rechner statt Runner; Auslöser `main` und PR-Label `dev-pc`. Vor einem PR
  wird die Datenbank von `main` gesichert und danach zurückgeholt; Windows-Hinweis nach jedem Build, dazu Protokoll.
- Entscheid 2026-12-22 (Kacheln, #219): KW-E2 = Weg B (Pflichtprüfung mit Bestätigung); KW-E3 = Grundliste der Werkzeuge
  zentral im Blueprint, mit begründeten Zusätzen je Repository.
- Entscheid 2026-12-22 (Kachel, #221): Pages darf mit Begründung in jedem Repository ausbleiben, auch in öffentlichen.
- Entscheid 2026-12-20 (Kacheln K1–K6, #210/#211): Abschlussregeln wie in
  `docs/entscheide/ENTSCHEIDE-ABSCHLUSSREGELN-2026-12.md`; Sammlungen bleiben Vorrat, als erledigt nur mit
  Versions-Meilenstein; keine repo-übergreifenden Issues und PRs. #207 und #208 in 0.15.0 aufgenommen (Kachel).
- Entscheid 2026-12-17 (#195, KI): «Pakete aus Releases» ändert nur den Abschnitt, aus dem die Angabe gelesen wurde;
  `peerDependencies` bleiben (Verträglichkeitsbereich).
- Entscheid 2026-12-17 (#187): Variante A – Status-Label wechselt beim Merge auf `_3 Beta-Test`, Ausnahme für
  Teil-PRs heisst `Teil von #n`, beim Öffnen eines PR wechselt `_1 bereit` automatisch auf `_2 in Arbeit`.

- Entscheid 2026-12-17 (#182): Auf der Seite KI-Anweisungen gibt es «Update im Projekt auslösen» und «Update in
  allen Projekten auslösen» (Workflow «Blueprint aktualisieren» sofort starten, Merge nur nach Freigabe). Getestet
  und geschlossen.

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
