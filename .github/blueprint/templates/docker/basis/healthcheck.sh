#!/bin/sh
# Healthcheck des Basis-Images (GitHub-Blueprint, #166).
#   web                HEALTH_URL antwortet mit 2xx (curl bzw. wget)
#   worker, scheduler  HEALTH_DATEI ist jünger als HEALTH_MAX_ALTER Sekunden (der Prozess berührt sie regelmässig,
#                      z. B. «touch /tmp/herzschlag»); ohne Datei genügt, dass Prozess 1 läuft
set -eu

case "${ROLLE:-web}" in
  web)
    url="${HEALTH_URL:-http://127.0.0.1:8080/health}"
    if command -v curl >/dev/null 2>&1; then
      exec curl -fsS -o /dev/null --max-time 4 "$url"
    elif command -v wget >/dev/null 2>&1; then
      exec wget -q -O /dev/null -T 4 "$url"
    fi
    echo "healthcheck: weder curl noch wget im Image (ARG PAKETE)" >&2
    exit 1
    ;;
  *)
    datei="${HEALTH_DATEI:-/tmp/herzschlag}"
    if [ -f "$datei" ]; then
      alter=$(($(date +%s) - $(date -r "$datei" +%s)))
      [ "$alter" -le "${HEALTH_MAX_ALTER:-300}" ]
      exit $?
    fi
    kill -0 1
    ;;
esac
