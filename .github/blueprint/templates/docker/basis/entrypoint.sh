#!/bin/sh
# Entrypoint des Basis-Images (GitHub-Blueprint, #166). Rolle aus dem ersten Argument bzw. ROLLE:
#   web        WEB_BEFEHL         (z. B. Webserver bzw. PHP-FPM)
#   worker     WORKER_BEFEHL      (Warteschlange)
#   scheduler  SCHEDULER_BEFEHL   (geplante Aufgaben)
# Jedes andere Argument wird direkt ausgeführt (z. B. «sh» zur Fehlersuche). Als root startet nichts.
set -eu

if [ "$(id -u)" = "0" ]; then
  echo "entrypoint: läuft als root – abgebrochen (USER app im Image bzw. kein «user: root» im Compose)" >&2
  exit 65
fi

rolle="${1:-${ROLLE:-web}}"
case "$rolle" in
  web) befehl="${WEB_BEFEHL:-}" ;;
  worker) befehl="${WORKER_BEFEHL:-}" ;;
  scheduler) befehl="${SCHEDULER_BEFEHL:-}" ;;
  *) exec "$@" ;;
esac

if [ -z "$befehl" ]; then
  echo "entrypoint: kein Befehl für die Rolle «$rolle» – $(echo "$rolle" | tr '[:lower:]' '[:upper:]')_BEFEHL setzen" >&2
  exit 64
fi

export ROLLE="$rolle"
exec sh -c "$befehl"
