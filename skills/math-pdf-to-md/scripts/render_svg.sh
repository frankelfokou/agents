#!/usr/bin/env bash
# Rasterizza un SVG su fondo scuro, in un riquadro largo N px.
# Il fondo scuro serve a verificare due cose insieme: che la figura si veda
# intera in un pannello stretto e che abbia un fondo proprio (quindi risulti
# leggibile anche con tema scuro).
#
# Uso:   render_svg.sh figura.svg 344 [--out file.png]
set -euo pipefail

svg=${1:?uso: render_svg.sh figura.svg LARGHEZZA [--out file.png]}
width=${2:?manca la larghezza in px}
shift 2

out=""
while [ $# -gt 0 ]; do
  case "$1" in
    --out) shift; out=$1;;
  esac
  shift
done

CHROME=${CHROME:-$(ls -d "$HOME"/.cache/puppeteer/chrome/*/chrome-linux64/chrome 2>/dev/null | head -1)}
if [ -z "$CHROME" ]; then
  CHROME=$(command -v google-chrome || command -v chromium || true)
fi
[ -n "$CHROME" ] || { echo "chrome non trovato: imposta CHROME" >&2; exit 2; }

html=$(mktemp /tmp/render_svg_XXXX.html)
cat > "$html" <<EOF
<!doctype html><meta charset="utf-8">
<style>
 html,body{margin:0;background:#101010}
 .box{width:${width}px}
 img{display:block;width:100%}
</style>
<div class="box"><img src="file://$(realpath "$svg")"></div>
EOF

out=${out:-/tmp/$(basename "${svg%.svg}")_${width}.png}
"$CHROME" --headless --disable-gpu --no-sandbox --allow-file-access-from-files \
  --hide-scrollbars --window-size=$((width)),1400 \
  --screenshot="$out" "file://$html" >/dev/null 2>&1
rm -f "$html"
echo "$out"
