#!/usr/bin/env bash
# {{name}} auf dem eigenen Rechner in Docker bauen und starten (GitHub-Blueprint, #246). Nur mit erfundenen Daten;
# dev, test und prod laufen nicht über dieses Skript. Unter Windows in der Git Bash.
#
#   bash docker/lokal.sh --ohne-pull    ausgecheckten Stand bauen, danach den Container ersetzen
#   bash docker/lokal.sh --nur-bauen    nur das Image bauen, der laufende Container bleibt unberührt
#
# Vertrag für Werkzeuge, die alle Module gleich bedienen (docs/GITHUB-ABLAUF.md §6 «Lokal in Docker»):
#   - keine Rückfrage, keine Tests und Prüfungen, nichts von GitHub holen
#   - schlägt das Bauen fehl, läuft der bisherige Container weiter; Daten in Volumes bleiben immer
#   - Rückgabewert 0 nur, wenn der Container gesund läuft (bei --nur-bauen: wenn das Image gebaut ist)
#   - letzte Zeile bei Erfolg: «Bereit: <Adresse> (Stand <Commit>)»
# Werte aus [lokal] in .github/blueprint.toml; diese Datei gehört danach dem Projekt und darf angepasst werden.
set -euo pipefail

PROJEKT={{lokal_projekt}}
COMPOSE_DATEIEN=({{lokal_compose}})
DIENST={{lokal_dienst}}
PORT={{lokal_port}}
# Git Bash soll Pfade in Docker-Befehlen nicht in Windows-Pfade umschreiben
export MSYS_NO_PATHCONV=1

fehler() {
    printf '\n[Fehler] %s\n' "$*" >&2
    exit 1
}

main() {
    local nur_bauen=nein datei stand adresse
    case "${1:-}" in
        --ohne-pull | "") ;;
        --nur-bauen) nur_bauen=ja ;;
        *) fehler "Unbekannte Angabe: $1 (erlaubt: --ohne-pull, --nur-bauen)" ;;
    esac

    cd "$(dirname "${BASH_SOURCE[0]}")/.."
    command -v docker > /dev/null || fehler "Docker fehlt: https://www.docker.com/products/docker-desktop/"
    docker info > /dev/null 2>&1 || fehler "Docker läuft nicht. Bitte Docker Desktop starten."

    local compose=(docker compose -p "$PROJEKT")
    for datei in "${COMPOSE_DATEIEN[@]}"; do
        [ -f "$datei" ] || fehler "$datei fehlt ([lokal] compose in .github/blueprint.toml)."
        compose+=(-f "$datei")
    done

    # In der Compose-Datei als Build-Argumente verwendbar, damit die Anwendung ihren Stand anzeigen kann
    stand="$(git rev-parse --short HEAD)"
    LOKAL_BUILD="$(git rev-parse HEAD)"
    LOKAL_BUILD_DATE="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    export LOKAL_BUILD LOKAL_BUILD_DATE

    echo "Image bauen (Stand $stand) …"
    "${compose[@]}" build || fehler "Bauen fehlgeschlagen. Ein bisheriger Container bleibt unverändert."
    if [ "$nur_bauen" = ja ]; then
        echo "Gebaut: Stand $stand"
        return 0
    fi

    echo "Container ersetzen …"
    if ! "${compose[@]}" up -d --no-build --force-recreate --remove-orphans --wait --wait-timeout 300; then
        "${compose[@]}" logs --tail=60 "$DIENST" >&2 || true
        fehler "Der Container startet nicht oder ist nicht gesund, Protokoll oben."
    fi

    # Abgelöste Images dieses Projekts entfernen, andere bleiben
    docker image prune -f --filter "label=com.docker.compose.project=$PROJEKT" > /dev/null 2>&1 || true

    adresse="$("${compose[@]}" port "$DIENST" "$PORT" 2> /dev/null | head -n 1 || true)"
    echo "Bereit: http://localhost:${adresse##*:} (Stand $stand)"
}

# In einer Zeile mit exit: Die Datei darf sich ändern, während sie läuft
main "$@"; exit
