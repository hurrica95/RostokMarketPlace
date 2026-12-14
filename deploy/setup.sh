#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
domain="${1:?Specify the hostname}"
[[ "$domain" =~ ^[a-zA-Z0-9.-]+$ ]] || exit 1
[[ "$(basename "$PWD")" == rostok && -d ../public_html ]] || exit 1
for f in site.wsgi .htaccess index.html index.php; do
  if [[ -e ../public_html/$f ]]; then
    echo "Existing site file: $f. Use a separate empty domain."
    exit 1
  fi
done
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c 'import sqlite3; assert sqlite3.sqlite_version_info >= (3,31), sqlite3.sqlite_version'
if [[ ! -e .env ]]; then
  (umask 077; printf 'HOSTS=%s\nHTTPS=1\nDEBUG=0\nSECRET_KEY=%s\n' "$domain" "$(python -c 'import secrets; print(secrets.token_urlsafe(55))')" > .env)
fi
python manage.py migrate --noinput
python manage.py seed
python manage.py collectstatic --noinput
python manage.py check --deploy
mkdir -p ../public_html/media
cp deploy/.htaccess deploy/site.wsgi ../public_html/
