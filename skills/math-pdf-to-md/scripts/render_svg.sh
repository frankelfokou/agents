#!/usr/bin/env bash
# Rasterizza un SVG su fondo bianco (o scuro) in un riquadro di larghezza data.
#
# Uso:   render_svg.sh figura.svg 344 [--dark] [--out file.png]
# Serve a verificare che la figura si veda intera in un pannello stretto e che
# resti leggibile con tema scuro.
set -euo pipefail

svg=${1:?uso: render_svg.sh figura.svg LARGHEZZA [--dark] [--out file.png]}
width=${2:?manca la larghezza in px}
shift 2

bg="#ffffff"; box="#f5f5f5"; out=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dark) bg="#1e1e1e"; box="#262626";;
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
 body{margin:0;background:$bg}
 .box{width:${width}px;padding:8px;box-sizing:border-box;background:$box}
 img{max-width:100%;display:block;margin:0 auto}
</style>
<div class="box"><img src="file://$(realpath "$svg")"></div>
EOF

out=${out:-/tmp/$(basename "${svg%.svg}")_${width}.png}
"$CHROME" --headless --disable-gpu --no-sandbox --allow-file-access-from-files \
  --hide-scrollbars --window-size=$((width + 60)),1200 \
  --screenshot="$out" "file://$html" >/dev/null 2>&1
rm -f "$html"
echo "$out"
