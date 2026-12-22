#!/bin/sh
# Startet dein Gildwerk-Portal und oeffnet den Browser. / Starts your Gildwerk portal and opens the browser.
HIER="$(cd "$(dirname "$0")" && pwd)" || exit 1
PY=''
for p in python3 python3.14 python3.13 python3.12 python3.11 python3.10 /usr/local/bin/python3 /opt/homebrew/bin/python3; do
  if "$p" -I -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  [ "$(uname)" = Darwin ] && open 'https://www.python.org/downloads/'
  printf '\n  %s\n  %s\n  [Enter] ' 'Python 3.10 oder neuer fehlt noch. Bitte installieren, danach diese Datei nochmals starten.' \
    'Python 3.10 or newer is missing. Please install it, then start this file again.'
  read -r _
  exit 1
fi
exec "$PY" "$HIER/standalone/gildwerk_portal.py" "$@"
