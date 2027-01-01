#!/usr/bin/env bash
# Probe-Modul (#254, EduKSX-Architektur KONZEPT-MODULVORLAGE M5 und §4.4): erzeugt ein neues Laravel-Projekt, macht daraus mit
# eduksx/core und dem Blueprint ein Modul und prüft es. So fällt auf, wenn Vorlage, Core und Laravel nicht mehr
# zusammenpassen. Nichts wird veröffentlicht; der Ordner gehört in ein temporäres Verzeichnis.
#
#   probe-modul.sh anlegen|core|blueprint ORDNER     Braucht PHP 8.5, Composer, Git und Python ab 3.11
set -euo pipefail

schritt="${1:?Schritt fehlt: anlegen, core oder blueprint}"
ordner="${2:?Ordner fehlt}"
quelle="$(cd "$(dirname "$0")/../../.." && pwd)"
composer() { bash "$quelle/.github/actions/composer/composer.sh" "$@" < /dev/null; }   # wiederholt bei HTTP 429

case "$schritt" in
  anlegen)
    composer create-project laravel/laravel "$ordner" --no-interaction --no-progress
    cd "$ordner"
    composer require eduksx/core --no-interaction --no-progress
    composer require --dev larastan/larastan --no-interaction --no-progress
    echo "EDUKSX_MODULE=probe" | tee -a .env >> .env.example
    composer show --direct --format=text
    ;;

  core)
    cd "$ordner"
    php artisan eduksx:module-init
    # Wiederholbar: Der zweite Lauf findet nichts mehr zu tun und keine Abweichung
    zweiter="$(php artisan eduksx:module-init)"
    echo "$zweiter"
    grep -q "Modulvorlage vollständig" <<< "$zweiter"
    if grep -Eq "^(angelegt|angepasst|ergänzt):" <<< "$zweiter"; then
      echo "::error::Der zweite Lauf von eduksx:module-init ändert noch etwas"
      exit 1
    fi
    ;;

  blueprint)
    cd "$ordner"
    unset GITHUB_ACTIONS GITHUB_REPOSITORY      # wie am Arbeitsplatz: In Actions legt apply.py keine Workflows an
    git init -q -b main
    cat > ../probe-antworten.toml <<'TOML'
name = "EduKSX-Probe"
zweck = "Probe-Modul für den Test der Modulvorlage."
art = "web"
zielgruppe = ["öffentliche Organe"]
organ = "Kanton Zürich"
sichtbarkeit = "privat"
lizenz = "keine"
technik = ["PHP"]
hosting = "eigener Server / VPS"
auslieferung = ["Server"]
daten = "keine Personendaten"
schutzbedarf = "intern"
versionsdatei = "VERSION"
TOML
    python3 "$quelle/.github/blueprint/start.py" --ziel . --antworten ../probe-antworten.toml
    python3 - "$quelle" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/.github/blueprint")
import start
datei = Path(".github/blueprint.toml")
text = datei.read_text(encoding="utf-8")
for abschnitt, name, wert in (("agenten", "architektur_repo", "MarkusKeller8200/EduKSX-Architektur"),
                              ("dependabot", "oekosysteme", ["github-actions", "composer", "npm", "docker"]),
                              ("dependabot", "eigene_pakete", ["eduksx/core"])):
    text = start.set_value(text, abschnitt, name, wert)
datei.write_text(text, encoding="utf-8")
PY
    python3 "$quelle/.github/blueprint/apply.py" --ziel . --repo probe/eduksx-probe --nur-dateien
    git add -A
    python3 "$quelle/.github/blueprint/tests/probe_profil.py" .
    ;;

  *) echo "Unbekannter Schritt: $schritt" >&2; exit 2 ;;
esac
