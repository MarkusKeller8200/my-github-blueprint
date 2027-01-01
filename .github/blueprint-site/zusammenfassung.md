# Was der Blueprint alles macht

Stand: 01.01.2027, Version 0.18.0 · Gleicher Inhalt zum Bearbeiten: [Claude-Dokument](https://claude.ai/artifact/VQGy7xqjts1QVrVwKvCb4P)

## Kurzfassung

Der Blueprint richtet neue und bestehende GitHub-Projekte nach festen Regeln ein und hält sie danach auf diesem Stand. Er taugt für Desktop- und Web-Anwendungen und ist aus TagStudio und einer Schul-Webanwendung entstanden.

- **Einrichten:** Start-Checkliste beantworten, Probelauf ansehen, anwenden. Ins Projekt kommt nur, was es braucht.
- **Durchsetzen:** Pflichtregeln (About, Dokumente, Pages, Unterstützung, Issues, Versionierung, DEV/TEST/PROD, KI-Übergabe, KI-Agenten) werden monatlich geprüft.
- **Arbeitsablauf:** Meldungen als Issues mit Freigabe, Status-Labels, Meilensteine, Releases nach festen Regeln.
- **Nachführen:** Jeder neue Blueprint-Stand kommt montags als Pull Request in jedes Projekt und wird bei grünen Prüfungen selbst gemergt; das Projekt meldet sich danach beim Blueprint.
- **Überblick:** Eine Webseite auf GitHub Pages zeigt Funktionen, Versionen, alle Projekte und fertige KI-Anweisungen.

Veröffentlicht ist **0.18.0** (01.01.2027); neuere Stände nennt die Seite [Versionen](https://markuskeller8200.github.io/my-github-blueprint/versionen.html). Alles läuft mit der Python-Standardbibliothek und der `gh`-CLI, ohne zusätzliche Pakete.

## Neues Projekt einrichten

Ein Projekt entsteht in fünf Schritten vom Blueprint aus; die Werkzeuge bleiben im Blueprint und arbeiten gegen das Ziel-Repository.

1. **Start-Checkliste** (`start.py`, bis 39 Fragen): Art (Web, Desktop, beides), Sichtbarkeit, Lizenz, Schutzbedarf, Umgebungen, Funktionen. Mit Claude in Runden mit Antworten zum Anklicken.
2. **Probelauf** (`apply.py --probelauf`): zeigt, welche Dateien und Einstellungen entstehen.
3. **Anwenden** (`apply.py`): schreibt Dateien und setzt Repository-Einstellungen per API.
4. **Prüfen und committen** im Projekt.
5. **Pushen**, danach die Liste «Von Hand» abarbeiten (z. B. Social Preview, «Include in the home page»).

Was dabei ins Projekt kommt:

- **Konfiguration** `.github/blueprint.toml` mit allen Werten; eine Schema-Prüfung meldet unbekannte Schlüssel.
- **Dokumente:** README, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, LICENSE, CHANGELOG, PR-Vorlage, Ablaufbeschreibung, Steckbrief `docs/PROJEKTSTART.md`, bei Personendaten `docs/DATENSCHUTZ.md` und das Register der Auflagen `docs/DATENSCHUTZ-AUFLAGEN.md`.
- **KI-Übergabe:** AGENTS.md, CLAUDE.md, Übergabe und Projektstand mit Archiv; auf Wunsch ein Entwicklungsteam für Claude Code (Subagents und Skills). Die Abläufe stehen im Skill `github-ablauf`.
- **Issue-Formulare und Labels** für Fehler, Verbesserung, Funktion, optional Plugin, GUI, Übersetzung.
- **Nur die eingeschalteten Workflows** und ihre Skripte, alle Actions auf Commit-SHAs gepinnt.
- **Repository-Einstellungen:** Rulesets und Branch-Schutz, Secret Scanning, Dependabot, CodeQL, Actions-Richtlinien, Umgebungen.
- **Pages-Startseite** und Unterstützen-Seite (GitHub Sponsors, Ko-fi) mit eigenen SVG-Knöpfen. Die Startseite zeigt Version und Neuerungen, die Unterseite `einstellungen.html` die Repository-Einstellungen mit Abweichungen.
- **Auf Wunsch für Docker:** `docker/lokal.sh` als einheitlicher Einstieg auf dem eigenen Rechner (`[lokal]`), signierte Container-Images mit gemeinsamem Basis-Image (`[container]`).

Bestehende Repositorys gehen mit denselben Befehlen; vorhandene Dateien werden nie überschrieben. Wer «Use this template» nutzt, entfernt den Ballast mit `apply.py --aufraeumen`.

## Regeln und automatische Prüfungen

Neun Pflichtregeln gelten in jedem Projekt, öffentlich wie privat: About (Beschreibung, Website, mindestens 3 Topics), Dokumente, GitHub Pages, Unterstützung, Issues und Meilensteine, Versionierung mit Releases und SBOM, DEV/TEST/PROD, Übergabe an KI und Sicherheitsregeln für KI-Agenten. Ausnahmen: Bei proprietärer Lizenz entfällt die Sponsor-Seite, ab Schutzbedarf «vertraulich» ist Pages freiwillig. Weitere bewusste Ausnahmen stehen mit Begründung in `[konformitaet] abweichungen`.

Diese Workflows laufen im Projekt, sofern eingeschaltet:

| Workflow                       | Wann                                     | Was er macht                                                                                                              |
| ------------------------------ | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Konformität prüfen             | am 2. jedes Monats, bei Änderung         | Prüft die Pflichtregeln; Abweichungen kommen in ein Issue, das sich selbst schliesst                                      |
| Einstellungen anwenden         | bei Änderung der Konfiguration, von Hand | Setzt Repository-Einstellungen per API (Token nötig)                                                                      |
| Prüfungen                      | bei Push und Pull Request                | Tests und Prüfungen aus der Konfiguration, je Zielsystem, auch Oberflächentests                                           |
| CodeQL erweitert               | bei Code-Änderung, montags               | Sicherheitsanalyse des Codes; Funde als Issues                                                                            |
| Fremdkomponenten prüfen        | am 1. jedes Monats                       | Meldet neue Versionen, Lizenzwechsel oder archivierte Repositorys verwendeter Bibliotheken in einem Issue                 |
| Pakete aus Releases            | täglich                                  | Holt neue Paketstände aus GitHub-Releases als Pull Request                                                                |
| Aufräumen / Branches aufräumen | sonntags, nach Merge                     | Löscht alte Workflow-Durchläufe, gemergte Branches und solche, deren Pull Request seit 7 Tagen ohne Merge geschlossen ist |
| Abhängigkeiten prüfen          | täglich, bei geänderter Sperrdatei       | Sucht bekannte Lücken mit `composer audit`, `npm audit` und `pip-audit`; rot ab der eingestellten Schwelle                |
| Blueprint aktualisieren        | montags                                  | Schlägt den neuen Blueprint-Stand als Pull Request vor und schliesst überholte                                            |
| Blueprint mergen               | montags, dienstags, donnerstags          | Mergt diesen Pull Request, wenn alle Prüfungen grün sind und nichts von Hand zu klären ist                                |
| Dependabot mergen              | täglich, ab Werk aus                     | Mergt kleine Dependabot-Updates bei grünen Prüfungen (`[dependabot] auto_merge = true`)                                   |

Abhängigkeiten pflegen Dependabot (öffentliche und interne Pakete aus einem Paketregister) und «Pakete aus Releases». Vom Blueprint aus prüft `konformitaet.py --alle` alle eigenen Repositorys auf einmal. Entwurfs-PRs prüfen nur schnell; vor dem Merge läuft alles.

## Arbeitsablauf, Meilensteine und Releases

Jede Änderung läuft als Issue mit Freigabe durch fünf Stationen; ein Release entsteht erst, wenn der Meilenstein der Version leer ist.

1. Meldung über ein Formular: Label `triage`, automatisch in einer Sammlung (Fehler, Verbesserungen, Funktionen).
2. Freigabe: `_1 bereit`, Zuordnung zum Release-Meilenstein «X.Y.Z – …».
3. Umsetzung: `_2 in Arbeit`, sobald ein Pull Request mit `Refs #n` offen ist; CHANGELOG unter «Unveröffentlicht».
4. Gemergt: `_3 Beta-Test` mit Testliste zum Abhaken.
5. Abgehakt: Issue geschlossen, Status-Labels weg. Ist noch ein Kästchen offen, öffnet der Workflow das Issue wieder, ebenso bei einem erledigten Issue ohne Versions-Meilenstein.

Release-Regeln:

- **Meilenstein = Version.** Release nur, wenn alle Issues zu sind und keins mehr auf `_3 Beta-Test` steht.
- `release.py set X.Y.Z --commit` setzt die Version; `release.yml` legt Tag und Release an, sobald der Commit grün ist, schliesst den Meilenstein und legt den nächsten an.
- **DEV** `X.Y.Z-dev.N` nur auf DEV und ohne Tag, **Beta** `X.Y.Z-beta.N` nur auf TEST, **PROD** nur finale Versionen.
- Am Release hängen SBOM (`sbom.spdx.json`), Prüfsummen-Datei und bei öffentlichen Desktop-Projekten der Herkunftsnachweis der Installer.
- Projekte mit eigenem Release-Workflow schalten `release.yml` über `versionierung.release_workflow` ab.
- Meilensteine lassen sich per Kommentar verwalten: `/milestone …`, auch `/milestone move`, um offene Issues in den nächsten Meilenstein zu schieben.

## Projekte aktuell halten

Jede Blueprint-Änderung, die Projekte betrifft, bekommt eine eigene Version und kommt montags automatisch als Pull Request in jedes eingerichtete Projekt.

- **Update-PR:** Der Workflow «Blueprint aktualisieren» vergleicht montags den Stand und schlägt neue Laufzeitdateien und Konfigurationsschlüssel vor. Bestehende Werte bleiben.
- **Auto-Merge:** Finale Versionen mergt das Projekt ab Werk selbst, wenn alle Prüfungen grün sind, auch mindestens eine eigene des Projekts, und nichts von Hand zu klären ist. Abschalten: `[aktualisieren] auto_merge = false`.
- **Referenz statt Kopie:** Mit `workflows_als = "referenz"` ruft das Projekt die Workflows des Blueprints auf, gepinnt auf einen Commit.
- **Schutz eigener Anpassungen:** `.github/blueprint/DATEIEN` hält je Datei eine Prüfsumme fest. Im Projekt geänderte Dateien werden als Konflikt gemeldet statt ersetzt; Dateien in `[aktualisieren] eigene_dateien` fasst das Update nie an.
- **Selbstmeldung:** Nach dem Merge meldet sich das Projekt beim Blueprint; die Seite «Projekte» zeigt die letzte Meldung, gescheiterte Meldungen, ausbleibende Update-PRs und lange offene Pull Requests.
- **Versionsstand:** `.github/blueprint/VERSION` im Projekt nennt den Stand; die Konformität meldet, wenn er hinter dem Blueprint liegt oder nur teilweise übernommen wurde.
- **Von Hand:** `apply.py --aktualisieren --probelauf` zeigt die Unterschiede je Datei.

Dafür braucht jedes Projekt zwei fein abgestufte Tokens als Secrets: `BLUEPRINT_ADMIN_TOKEN` (Einstellungen, Update-PRs und Auto-Merge, Pakete aus Releases) und `BLUEPRINT_MELDE_TOKEN` (Meldung an den Blueprint). Fehlt eines, zeigen die Workflows nur einen Hinweis. Ab 60 Tagen vor dem Ablauf warnen «Konformität prüfen» und die Projekte-Übersicht.

## Webseite des Blueprints

Die Webseite auf GitHub Pages wird bei jeder Änderung neu gebaut und hat vier Seiten.

| Seite                                                                                        | Inhalt                                                                                                                                                                                          |
| -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Startseite](https://markuskeller8200.github.io/my-github-blueprint/)                        | Ablauf, was drin ist, Neues seit 0.3, Anwenden                                                                                                                                                  |
| [Versionen](https://markuskeller8200.github.io/my-github-blueprint/versionen.html)           | Alle Blueprint-Versionen mit ihren Änderungen                                                                                                                                                   |
| [Projekte](https://markuskeller8200.github.io/my-github-blueprint/projekte.html)             | Alle eingerichteten Projekte mit Blueprint-Stand, Konformität und letzter Meldung; private Repositorys nur als Anzahl. Neu gebaut nach Meldungen der Projekte, am 3. jedes Monats und dienstags |
| [KI-Anweisungen](https://markuskeller8200.github.io/my-github-blueprint/ki-anweisungen.html) | Fertige Anweisungen zum Kopieren für Einrichten, Aktualisieren und Nachziehen, ohne feste Version                                                                                               |

## Grenzen und offene Punkte

Der Blueprint regelt GitHub-Repositorys, nicht den Inhalt der Projekte und nicht Auftritte im Internet oder in sozialen Medien (die gehören in ein eigenes Repository).

- **Von Hand ohne API** (Social Preview, «Include in the home page», Tokens): Die KI setzt diese Punkte auf Rückfrage im eingebauten Browser direkt bei GitHub. Bestätigungen mit Passkey oder Passwort macht die verantwortliche Person selbst.
- **Ab Werk aus:** Auto-Merge für Dependabot und die Bestätigung geschützter Pfade (`[geschuetzte_pfade]`).
- **Offene Arbeiten** stehen in den [Issues](https://github.com/MarkusKeller8200/my-github-blueprint/issues) und in der [Übergabe](https://github.com/MarkusKeller8200/my-github-blueprint/blob/main/UEBERGABE.md).

Quellen: [README](https://github.com/MarkusKeller8200/my-github-blueprint#readme), [CHANGELOG](https://github.com/MarkusKeller8200/my-github-blueprint/blob/main/CHANGELOG.md), offene Issues im Repository.
