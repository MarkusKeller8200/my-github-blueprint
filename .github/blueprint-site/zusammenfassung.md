# Was der Blueprint alles macht

Stand: 16.12.2026 · Fassung zum Bearbeiten: [Claude-Dokument](https://claude.ai/artifact/VQGy7xqjts1QVrVwKvCb4P)

## Kurzfassung

Der Blueprint richtet neue und bestehende GitHub-Projekte nach festen Regeln ein und hält sie danach auf diesem Stand. Er taugt für Desktop- und Web-Anwendungen und ist aus TagStudio und einer Schul-Webanwendung entstanden.

- **Einrichten:** Start-Checkliste beantworten, Probelauf ansehen, anwenden. Ins Projekt kommt nur, was es braucht.
- **Durchsetzen:** Pflichtregeln (About, Dokumente, Pages, Unterstützung, Issues, Versionierung, DEV/TEST/PROD, KI-Übergabe) werden monatlich geprüft.
- **Arbeitsablauf:** Meldungen als Issues mit Freigabe, Status-Labels, Meilensteine, Releases nach festen Regeln.
- **Nachführen:** Jeder neue Blueprint-Stand kommt montags als Pull Request in jedes Projekt; das Projekt meldet sich danach beim Blueprint.
- **Überblick:** Eine Webseite auf GitHub Pages zeigt Funktionen, Versionen, alle Projekte und fertige KI-Anweisungen.

Aktuell veröffentlicht ist **0.11.1** (11.12.2026); auf main liegt 0.12.0-beta.3. Alles läuft mit der Python-Standardbibliothek und der `gh`-CLI, ohne zusätzliche Pakete.

## Neues Projekt einrichten

Ein Projekt entsteht in fünf Schritten vom Blueprint aus; die Werkzeuge bleiben im Blueprint und arbeiten gegen das Ziel-Repository.

1. **Start-Checkliste** (`start.py`, bis 39 Fragen): Art (Web, Desktop, beides), Sichtbarkeit, Lizenz, Schutzbedarf, Umgebungen, Funktionen. Mit Claude in Runden mit Antworten zum Anklicken.
2. **Probelauf** (`apply.py --probelauf`): zeigt, welche Dateien und Einstellungen entstehen.
3. **Anwenden** (`apply.py`): schreibt Dateien und setzt Repository-Einstellungen per API.
4. **Prüfen und committen** im Projekt.
5. **Pushen**, danach die Liste «Von Hand» abarbeiten (z. B. Social Preview, «Include in the home page»).

Was dabei ins Projekt kommt:

- **Konfiguration** `.github/blueprint.toml` mit allen Werten; eine Schema-Prüfung meldet unbekannte Schlüssel.
- **Dokumente:** README, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, LICENSE, CHANGELOG, PR-Vorlage, Ablaufbeschreibung, Steckbrief `docs/PROJEKTSTART.md`, bei Personendaten `docs/DATENSCHUTZ.md`.
- **KI-Übergabe:** AGENTS.md, CLAUDE.md, Übergabe und Projektstand mit Archiv; auf Wunsch ein Entwicklungsteam für Claude Code (Subagents und Skills).
- **Issue-Formulare und Labels** für Fehler, Verbesserung, Funktion, optional Plugin, GUI, Übersetzung.
- **Nur die eingeschalteten Workflows** und ihre Skripte, alle Actions auf Commit-SHAs gepinnt.
- **Repository-Einstellungen:** Rulesets und Branch-Schutz, Secret Scanning, Dependabot, CodeQL, Actions-Richtlinien, Umgebungen.
- **Pages-Startseite** und Unterstützen-Seite (GitHub Sponsors, Ko-fi) mit eigenen SVG-Knöpfen.

Bestehende Repositorys gehen mit denselben Befehlen; vorhandene Dateien werden nie überschrieben. Wer «Use this template» nutzt, entfernt den Ballast mit `apply.py --aufraeumen`.

## Regeln und automatische Prüfungen

Acht Pflichtregeln gelten in jedem Projekt, öffentlich wie privat: About (Beschreibung, Website, mindestens 3 Topics), Dokumente, GitHub Pages, Unterstützung, Issues und Meilensteine, Versionierung mit Releases und SBOM, DEV/TEST/PROD und Übergabe an KI. Ausnahmen: Bei proprietärer Lizenz entfällt die Sponsor-Seite, ab Schutzbedarf «vertraulich» ist Pages freiwillig.

Diese Workflows laufen im Projekt, sofern eingeschaltet:

| Workflow                       | Wann                                     | Was er macht                                                                                              |
| ------------------------------ | ---------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Konformität prüfen             | am 2. jedes Monats, bei Änderung         | Prüft die Pflichtregeln; Abweichungen kommen in ein Issue, das sich selbst schliesst                      |
| Einstellungen anwenden         | bei Änderung der Konfiguration, von Hand | Setzt Repository-Einstellungen per API (Token nötig)                                                      |
| Prüfungen                      | bei Push und Pull Request                | Tests und Prüfungen aus der Konfiguration, je Zielsystem, auch Oberflächentests                           |
| CodeQL erweitert               | bei Push, PR, montags                    | Sicherheitsanalyse des Codes; Funde als Issues                                                            |
| Fremdkomponenten prüfen        | am 1. jedes Monats                       | Meldet neue Versionen, Lizenzwechsel oder archivierte Repositorys verwendeter Bibliotheken in einem Issue |
| Pakete aus Releases            | täglich                                  | Holt neue Paketstände aus GitHub-Releases als Pull Request                                                |
| Aufräumen / Branches aufräumen | sonntags, nach Merge                     | Löscht alte Workflow-Durchläufe und gemergte Branches                                                     |

Abhängigkeiten pflegen Dependabot (öffentliche Pakete) und Renovate (interne Pakete aus eigenen Repositorys). Vom Blueprint aus prüft `konformitaet.py --alle` alle eigenen Repositorys auf einmal.

## Arbeitsablauf, Meilensteine und Releases

Jede Änderung läuft als Issue mit Freigabe durch fünf Stationen; ein Release entsteht erst, wenn der Meilenstein der Version leer ist.

1. Meldung über ein Formular: Label `triage`, automatisch in einer Sammlung (Fehler, Verbesserungen, Funktionen).
2. Freigabe: `_1 bereit`, Zuordnung zum Release-Meilenstein «X.Y.Z – …».
3. Umsetzung: `_2 in Arbeit`, Commits mit `Refs #n`, CHANGELOG unter «Unveröffentlicht».
4. Ausgerollt: `_3 Beta-Test` mit Testliste zum Abhaken.
5. Abgehakt: Issue geschlossen, Status-Labels weg. Ist noch ein Kästchen offen, öffnet der Workflow das Issue wieder.

Release-Regeln:

- **Meilenstein = Version.** Release nur, wenn alle Issues zu sind und keins mehr auf `_3 Beta-Test` steht.
- `release.py set X.Y.Z --commit` setzt die Version; `release.yml` legt Tag und Release an, sobald der Commit grün ist, schliesst den Meilenstein und legt den nächsten an.
- **DEV** `X.Y.Z-dev.N` nur auf DEV und ohne Tag, **Beta** `X.Y.Z-beta.N` nur auf TEST, **PROD** nur finale Versionen.
- Am Release hängen SBOM (`sbom.spdx.json`), Prüfsummen-Datei und bei öffentlichen Desktop-Projekten der Herkunftsnachweis der Installer.
- Projekte mit eigenem Release-Workflow schalten `release.yml` über `versionierung.release_workflow` ab.
- Meilensteine lassen sich per Kommentar verwalten: `/milestone …`, neu auch `/milestone move`, um offene Issues in den nächsten Meilenstein zu schieben.

## Projekte aktuell halten

Jede Blueprint-Änderung, die Projekte betrifft, bekommt eine eigene Version und kommt montags automatisch als Pull Request in jedes eingerichtete Projekt.

- **Update-PR:** Der Workflow «Blueprint aktualisieren» vergleicht montags den Stand und schlägt neue Laufzeitdateien und Konfigurationsschlüssel vor. Bestehende Werte bleiben.
- **Schutz eigener Anpassungen:** `.github/blueprint/DATEIEN` hält je Datei eine Prüfsumme fest. Im Projekt geänderte Dateien werden als Konflikt gemeldet statt ersetzt; Dateien in `[aktualisieren] eigene_dateien` fasst das Update nie an.
- **Selbstmeldung:** Nach dem Merge meldet sich das Projekt beim Blueprint; die Seite «Projekte» zeigt die letzte Meldung.
- **Versionsstand:** `.github/blueprint/VERSION` im Projekt nennt den Stand; die Konformität meldet, wenn er hinter dem Blueprint liegt oder nur teilweise übernommen wurde.
- **Von Hand:** `apply.py --aktualisieren --probelauf` zeigt die Unterschiede je Datei.

Dafür braucht jedes Projekt zwei fein abgestufte Tokens als Secrets: `BLUEPRINT_ADMIN_TOKEN` (Einstellungen, Update-PRs, Pakete aus Releases) und `BLUEPRINT_MELDE_TOKEN` (Meldung an den Blueprint). Fehlt eines, zeigen die Workflows nur einen Hinweis.

## Webseite des Blueprints

Die Webseite auf GitHub Pages wird bei jeder Änderung neu gebaut und hat vier Seiten.

| Seite                                                                                        | Inhalt                                                                                                                                                             |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [Startseite](https://markuskeller8200.github.io/my-github-blueprint/)                        | Ablauf, was drin ist, Neues seit 0.3, Anwenden                                                                                                                     |
| [Versionen](https://markuskeller8200.github.io/my-github-blueprint/versionen.html)           | Alle Blueprint-Versionen mit ihren Änderungen                                                                                                                      |
| [Projekte](https://markuskeller8200.github.io/my-github-blueprint/projekte.html)             | Alle eingerichteten Projekte mit Blueprint-Stand, Konformität und letzter Meldung; private Repositorys nur als Anzahl. Neu gebaut am 3. jedes Monats und dienstags |
| [KI-Anweisungen](https://markuskeller8200.github.io/my-github-blueprint/ki-anweisungen.html) | Fertige Anweisungen zum Kopieren für Einrichten und Nachziehen, ohne feste Version                                                                                 |

## Grenzen und offene Punkte

Der Blueprint regelt GitHub-Repositorys, nicht den Inhalt der Projekte und nicht Auftritte im Internet oder in sozialen Medien (die gehören in ein eigenes Repository).

- **Von Hand ohne API** (Social Preview, «Include in the home page», Renovate-App, Tokens): Die KI setzt diese Punkte künftig auf Rückfrage selbst im eingebauten Browser direkt bei GitHub. In Umsetzung: [#159](https://github.com/MarkusKeller8200/my-github-blueprint/issues/159), [PR #160](https://github.com/MarkusKeller8200/my-github-blueprint/pull/160).
- **Version 0.12.0** liegt als 0.12.0-beta.3 auf main. Sie stammt aus drei bereits gemergten Pull Requests: [#153](https://github.com/MarkusKeller8200/my-github-blueprint/pull/153) Skills statt Spezialagenten (13.12.), [#156](https://github.com/MarkusKeller8200/my-github-blueprint/pull/156) `/milestone move` (15.12.) und [#158](https://github.com/MarkusKeller8200/my-github-blueprint/pull/158) mit #154, #155 und #157 (16.12.). Der Meilenstein 0.12.0 hat keine offenen Issues mehr; die finale 0.12.0 wartet auf deine Freigabe.

Quellen: [README](https://github.com/MarkusKeller8200/my-github-blueprint#readme), [CHANGELOG](https://github.com/MarkusKeller8200/my-github-blueprint/blob/main/CHANGELOG.md), offene Issues im Repository.
