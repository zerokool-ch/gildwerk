#!/bin/sh
# Startdatei aus dem Portal: verbindet diesen Rechner mit deinem Projekt.
# Start file from the portal: connects this computer to your project.
# Sie enthaelt nur einen Einmal-Code (30 Minuten), keinen Schluessel. / One-time code only (30 minutes), no key.
export GW_URL='@URL@' GW_CODE='@CODE@' GW_PROJEKT='@PROJEKT@' GILDWERK_LANG='@SPRACHE@'
ZIEL="$HOME/.gildwerk/werkzeuge"
cd "$HOME" || exit 1
halt() { printf '\n  %s\n  %s\n' "$1" "$2"; printf '  [Enter] '; read -r _; exit 1; }
PY=''
for p in python3 python; do
  if "$p" -I -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  [ "$(uname)" = Darwin ] && open 'https://www.python.org/downloads/'
  halt 'Python 3.9 oder neuer fehlt noch. Bitte installieren, danach diese Datei nochmals starten.' \
       'Python 3.9 or newer is missing. Please install it, then start this file again.'
fi
echo '  Gildwerk ...'
mkdir -p "$ZIEL"
PAKET=$(mktemp)
if curl -fsS -H "X-Gw-Code: $GW_CODE" -H "X-K9-Project: $GW_PROJEKT" "$GW_URL/api/pc/werkzeuge.zip" -o "$PAKET" 2>/dev/null; then
  "$PY" -I -m zipfile -e "$PAKET" "$ZIEL"
fi
rm -f "$PAKET"
[ -f "$ZIEL/gildwerk_helfer.py" ] || halt 'Das Portal ist nicht erreichbar, oder diese Datei ist abgelaufen. Hol dir im Portal eine neue.' \
  'The portal cannot be reached, or this file has expired. Get a new one in the portal.'
exec "$PY" "$ZIEL/gildwerk_helfer.py"
