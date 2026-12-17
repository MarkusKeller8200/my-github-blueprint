# syntax=docker/dockerfile:1
# Gemeinsames Basis-Image von {{name}} (GitHub-Blueprint, #166): eigener Benutzer (nie root), Healthcheck und ein
# Entrypoint für die Rollen web, worker und scheduler. Ein Image je Modul bleibt; die Module bauen darauf auf und
# setzen nur ihre Befehle:
#
#   FROM ghcr.io/OWNER/REPO-basis@sha256:…      (Digest aus dem Lauf von «container»)
#   ENV WEB_BEFEHL="php-fpm" WORKER_BEFEHL="php artisan queue:work" SCHEDULER_BEFEHL="php artisan schedule:work"
#   COPY --chown=app:app . /app
#
# Gebaut, signiert (cosign, ohne Schlüssel über OIDC) und mit Herkunftsnachweis versehen wird es vom Workflow
# «container» ([container] basis = true in .github/blueprint.toml).

# Ausgangs-Image, am besten mit Digest gepinnt (Dependabot «docker» hält ihn aktuell), z. B. php:8.4-fpm-bookworm
ARG BASIS=debian:bookworm-slim
FROM ${BASIS}

# Pakete für den Healthcheck (curl bzw. wget) und weitere, die alle Module brauchen
ARG PAKETE="curl ca-certificates"
ARG APP_UID=10001
USER root
RUN set -eu; \
    if [ -n "$PAKETE" ]; then \
      if command -v apt-get >/dev/null; then \
        apt-get update && apt-get install -y --no-install-recommends $PAKETE && rm -rf /var/lib/apt/lists/*; \
      elif command -v apk >/dev/null; then apk add --no-cache $PAKETE; fi; \
    fi; \
    if command -v useradd >/dev/null; then \
      groupadd -g "$APP_UID" app && useradd -u "$APP_UID" -g app -M -d /app -s /usr/sbin/nologin app; \
    else \
      addgroup -g "$APP_UID" app && adduser -u "$APP_UID" -G app -H -D -h /app -s /sbin/nologin app; \
    fi; \
    mkdir -p /app && chown app:app /app

COPY --chmod=0755 entrypoint.sh /usr/local/bin/entrypoint
COPY --chmod=0755 healthcheck.sh /usr/local/bin/healthcheck

WORKDIR /app
ENV ROLLE=web \
    HEALTH_URL=http://127.0.0.1:8080/health \
    HEALTH_DATEI=/tmp/herzschlag \
    HEALTH_MAX_ALTER=300
USER app:app
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 CMD ["/usr/local/bin/healthcheck"]
ENTRYPOINT ["/usr/local/bin/entrypoint"]
CMD ["web"]
