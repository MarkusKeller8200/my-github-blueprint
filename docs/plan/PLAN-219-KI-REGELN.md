# Plan: Regeln für KI-Agenten und Schutz der Steuerdateien (#219)

Stand: 22.12.2026 · Grundlage: EduKSX-Architektur `docs/KONZEPT-KI-WERKZEUGE.md` (KW1–KW17 beschlossen, KW-E1) ·
Freigabe: 22.12.2026 per Kachel «Alle drei, Schutzweg B» (KW-E2 = Weg B)

## Ziel

Alle Repositorys erhalten mit dem Update auf 0.16.0 dieselben Regeln für KI-Agenten. Änderungen an Dateien, die Agenten
und Workflows steuern, kommen nur auf den Hauptzweig, wenn die verantwortliche Person sie ausdrücklich bestätigt hat.

**Nachtrag 22.12.2026 (Markus):** Die technische Bestätigung (P2, P3) ist wegen des Mehraufwands vorerst ausgeschaltet
(`[geschuetzte_pfade] aktiv = false`) und lässt sich je Repository einschalten. Bis dahin gilt nur die Regel in `AGENTS.md`:
Der Agent nennt vor dem Merge jede geänderte geschützte Datei; keine Technik erzwingt es.

## Massnahmen

| Nr. | Massnahme                                                                                                                                        | Regel              | Status   |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ | -------- |
| P1  | Abschnitt «KI-Agenten: Sicherheit» in der Vorlage für `AGENTS.md`, Verweis in den Vorlagen für `CLAUDE.md` und Copilot                           | KW1–KW9, KW15–KW17 | Erledigt |
| P2  | Workflow «geschuetzte-pfade»: listet geschützte Dateien im Pull Request und setzt die Prüfung «Geschützte Pfade»; grün erst nach der Bestätigung | KW5                | Im Test  |
| P3  | Eigenes Ruleset, das diese Prüfung vor dem Merge verlangt, ohne Ausnahme für Admins                                                              | KW5                | Im Test  |
| P4  | Konformität: Workflows mit Modellaufruf nur mit erlaubten Auslösern, eigenen Rechten und Zeitlimit                                               | KW6                | Erledigt |
| P5  | Liste zugelassener Werkzeuge Dritter und Abgleich mit den MCP-Einstellungen im Repository                                                        | KW8                | Erledigt |
| P6  | Update in einem Projekt ausprobieren                                                                                                             | –                  | Erledigt |
| P7  | Bestätigung (P2, P3) einschalten und mit einem echten Pull Request erproben (#233)                                                               | KW5                | Offen    |

## So läuft die Bestätigung (P2)

1. Ändert ein Pull Request geschützte Dateien, schreibt der Workflow einen Kommentar mit der Dateiliste. Die Prüfung
   steht auf «wartet».
2. Die verantwortliche Person sieht die Dateien durch und kommentiert die angezeigte Zeile, z. B. `/geprueft 4f1c09ab72de`.
3. Die Prüfung wird grün. Der Code gehört zum Inhalt der geschützten Dateien: Ändert ein späterer Push sie, braucht es eine
   neue Bestätigung. Andere Änderungen lassen die Bestätigung gelten.

**Es zählt nur ein Kommentar, den die Person selbst auf GitHub schreibt.** Agenten schreiben zwar unter demselben
Konto, GitHub vermerkt aber die App (`performed_via_github_app`, bei Claude «claude»). Solche Kommentare und nachträglich
bearbeitete zählen nicht.

**Geschützt sind:** Workflows und eigene Actions, `.github/blueprint/` und `.github/blueprint.toml`, Dependabot und
Renovate, `CODEOWNERS`, `AGENTS.md`, `CLAUDE.md`, Copilot-Hinweise, `.claude/`, MCP-Einstellungen, Dev-Container. Weitere
Pfade je Projekt in `[geschuetzte_pfade] pfade`.

**Folge im Alltag, wenn eingeschaltet:** Auch Update-PRs des Blueprints und Dependabot-PRs für Actions brauchen die Bestätigung.

**Grenzen:**

- Ein Token, das die Person selbst angelegt hat (PAT) und das ein Agent benutzt, ist nicht unterscheidbar. KW4 verbietet
  das; der Workflow kann es nicht erkennen.
- Wer Schreibrecht hat, könnte in einem Branch einen Workflow anlegen, der dieselbe Prüfung grün setzt. Die Datei steht
  dann in der Liste, der Merge würde aber nicht aufgehalten.
- In privaten Repositorys mit Gratis-Plan (MarKusSX-Operation) gibt es keine Rulesets: Die Prüfung ist sichtbar, hält den
  Merge aber nicht auf.

## Entscheide

| Nr.   | Frage                                              | Optionen                                                                                                          | Empfehlung                                                                                                                          | Status                                |
| ----- | -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| KW-E2 | Technischer Weg für geschützte Pfade               | A CODEOWNERS / B Pflichtprüfung / C Hinweis                                                                       | B                                                                                                                                   | Erledigt (B, 22.12.2026; vorerst aus) |
| KW-E3 | Wo steht die Liste zugelassener Werkzeuge Dritter? | A zentral im Blueprint, mit begründeten Zusätzen je Repository / B nur zentral im Blueprint / C nur je Repository | A: eine Stelle zum Prüfen für alle, und ein einzelnes Projekt muss für ein eigenes Werkzeug nicht auf eine Blueprint-Version warten | Erledigt (A, 22.12.2026)              |

**Zu KW-E3, Stand heute:** In keinem der Repositorys ist ein MCP-Server eingetragen. Die Liste startet leer, jedes neue
Werkzeug fällt damit auf. Connectors und Erweiterungen im Claude-Konto stehen in keinem Repository; keine Prüfung hier
kann sie sehen. Sie sind einmal von Hand gegen KW8 durchzugehen (kein Zugriff auf Produktion oder Personendaten in
Entwicklungssitzungen).
