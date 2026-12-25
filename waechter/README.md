# Wächter: Zwischenstände automatisch im lokalen Docker

Der Wächter läuft auf dem Entwicklungsrechner und bringt neue Stände der Module ohne Zutun in den lokalen Docker (#247).
Er fragt GitHub alle 30 Sekunden ab und baut auf dem Rechner. Auf GitHub startet dafür kein Lauf. Nur für lokale
Container mit erfundenen Daten.

## Was läuft wann

- **Standard:** jeder Push auf `main`.
- **Pull Request mit Label `dev-pc`:** Der Container folgt diesem Branch bei jedem Push, bis das Label weg oder der PR
  geschlossen ist. Danach läuft wieder `main`. Sind mehrere PRs markiert, gilt der zuletzt markierte.
- PRs aus Forks werden nie gebaut.
- Kommen während eines Builds neue Pushes, wird danach nur der neuste Stand gebaut.
- Schlägt ein Build fehl, läuft der bisherige Container weiter. Der nächste Versuch folgt beim nächsten Push oder mit
  `nochmals`.

**Daten:** Vor dem Wechsel von `main` zu einem PR sichert der Wächter die Docker-Volumes des Moduls. Kommt `main` wieder dran,
holt er diesen Stand zurück; was während des PR eingegeben wurde, ist dann weg. Dazu hält er die Container kurz an.

**Meldung:** Windows-Hinweis nach jedem Build mit Modul und Commit, bei Fehlern mit Grund. Ein Klick öffnet die Anwendung bzw.
das Protokoll.

## Einrichten (Windows)

Voraussetzungen: Git für Windows, Docker Desktop (startet mit der Anmeldung) und Python ab 3.11.

1. Dieses Repository an einen festen Ort klonen und dort ausführen:
   `powershell -ExecutionPolicy Bypass -File waechter\einrichten.ps1`
2. In `%LOCALAPPDATA%\dev-pc-waechter\waechter.toml` die Module eintragen. Das Modul braucht `docker/lokal.sh` nach dem
   Vertrag in `docs/GITHUB-ABLAUF.md` §6.
3. Empfohlen: ein Token in `%LOCALAPPDATA%\dev-pc-waechter\token.txt` ablegen. Fine-grained, nur für die Module, nur mit
   «Pull requests: Read-only» und «Issues: Read-only». Ohne Token erlaubt GitHub 60 Abfragen je Stunde; ein Label wirkt dann
   erst nach einigen Minuten, Pushes auf den verfolgten Branch weiterhin sofort. Nach dem Ablegen `einrichten.ps1` nochmals ausführen.

Den Wächter aktualisieren: im Klon `git pull`, danach `einrichten.ps1`. Entfernen: `einrichten.ps1 -Entfernen`.

## Bedienen

| Befehl                          | Wirkung                                               |
| ------------------------------- | ----------------------------------------------------- |
| `waechter.cmd status`           | was läuft, was ist angehalten oder fehlgeschlagen     |
| `waechter.cmd anhalten <Modul>` | Modul bleibt, wie es ist                              |
| `waechter.cmd weiter <Modul>`   | Modul läuft wieder mit                                |
| `waechter.cmd nochmals <Modul>` | denselben Stand nochmals bauen                        |
| `waechter.cmd beenden`          | Wächter beenden; ein laufender Build wird noch fertig |

Alles liegt in `%LOCALAPPDATA%\dev-pc-waechter`: Einstellungen, eigene Klone (`klone`) und Protokolle (`protokoll`). Die
Arbeitsordner liest er höchstens, z. B. für `docker/.env`; er schreibt dort nie.

Vor `docker volume prune -a` aufpassen: Solange ein PR läuft, liegt der Stand von `main` in Volumes mit dem Namen
`waechter-main-…`, die gerade kein Container benutzt.
