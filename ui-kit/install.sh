#!/usr/bin/env bash
# install.sh — copia il kit UI nella cartella di un progetto, con brand opzionale.
#
#   install.sh <base> <destinazione> [--brand <brand.json>] [--layout <nome>] [--force]
#
#   base:         pico | tabler | franken
#   destinazione: cartella del progetto (relativa o assoluta); il kit finisce
#                 in <destinazione>/ui/, le regole in <destinazione>/DESIGN.md
#   --brand:      brand.json da brand/ (es. brand/posteitaliane/brand.json).
#                 Genera ui/brand/ con brand.css, logo, marchio, favicon,
#                 sprite delle icone brand e contrast.md
#   --layout:     dashboard (default) | list-detail — come si presenta la pagina,
#                 indipendente dalla base: è l'impaginato, non il framework
#   --force:      sovrascrive una installazione esistente
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
    sed -n '2,16p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 2
}

[ $# -ge 2 ] || usage
BASE="$1"; DEST="$2"; shift 2
BRAND=""; LAYOUT="dashboard"; FORCE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --brand) BRAND="${2:?manca il path di brand.json}"; shift 2 ;;
        --layout) LAYOUT="${2:?manca il nome del layout}"; shift 2 ;;
        --force) FORCE=1; shift ;;
        *) echo "opzione sconosciuta: $1" >&2; exit 2 ;;
    esac
done

case "$BASE" in
    pico)    VENDOR="pico.min.css" ;;
    tabler)  VENDOR="tabler.min.css" ;;
    franken) VENDOR="franken-core.min.css" ;;
    primer)  VENDOR="primer.css" ;;
    patternfly) VENDOR="patternfly.min.css" ;;
    carbon)  VENDOR="carbon.min.css" ;;
    clarity) VENDOR="clarity.min.css" ;;
    uswds)   VENDOR="uswds.min.css" ;;
    slds)    VENDOR="slds.min.css" ;;
    bulma)   VENDOR="bulma.min.css" ;;
    govuk)   VENDOR="govuk.min.css" ;;
    beer)    VENDOR="beer.min.css" ;;
    *) echo "base sconosciuta: $BASE (vedi bases.json)" >&2; exit 2 ;;
esac

[ -f "$KIT/bases/$VENDOR" ] || { echo "manca $KIT/bases/$VENDOR" >&2; exit 1; }
[ -f "$KIT/tokens/tokens.css" ] || python3 "$KIT/tokens/build.py" >/dev/null
if [ -n "$BRAND" ]; then
    [ -f "$BRAND" ] || { echo "brand.json non trovato: $BRAND" >&2; exit 1; }
fi

TARGET="$DEST/ui"
if [ -d "$TARGET" ] && [ "$FORCE" -ne 1 ]; then
    echo "esiste già: $TARGET" >&2
    echo "rilancia con --force per aggiornare, oppure indica un'altra destinazione" >&2
    exit 1
fi

mkdir -p "$TARGET"/{vendor,fonts,icons}
cp "$KIT/bases/$VENDOR"                  "$TARGET/vendor/$VENDOR"
if [ "$BASE" = "patternfly" ]; then
    cp -R "$KIT/bases/assets"            "$TARGET/vendor/assets"
fi
cp "$KIT/tokens/tokens.css"              "$TARGET/tokens.css"
cp "$KIT/tokens/base.json"               "$TARGET/tokens.base.json"
cp "$KIT/tokens/semantic.json"           "$TARGET/tokens.semantic.json"
cp "$KIT/tokens/build.py"                "$TARGET/tokens.build.py"
cp "$KIT/tokens/tokens.tailwind.css"     "$TARGET/tokens.tailwind.css"
cp "$KIT/base.css"                       "$TARGET/base.css"
cp "$KIT/fonts/inter-var.woff2"          "$TARGET/fonts/"
cp "$KIT/fonts/jetbrains-mono-var.woff2" "$TARGET/fonts/"
cp "$KIT/fonts/LICENSE-OFL.txt"          "$TARGET/fonts/"
cp "$KIT/icons/tabler-sprite.svg"        "$TARGET/icons/"
[ -f "$KIT/templates/$LAYOUT.html" ] || { echo "layout sconosciuto: $LAYOUT (dashboard|list-detail)" >&2; exit 2; }
cp "$KIT/templates/$LAYOUT.html"         "$TARGET/dashboard.html"
mkdir -p "$TARGET/layouts" && cp "$KIT"/templates/*.html "$TARGET/layouts/"
cp "$KIT/../skills/ui-internal/references/DESIGN.md" "$DEST/DESIGN.md"
# Il template nasce su Pico: allinea il <link> alla base scelta.
sed -i.bak "s|vendor/pico.min.css|vendor/$VENDOR|" "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"

BRAND_LINK=""
if [ -n "$BRAND" ]; then
    mkdir -p "$TARGET/brand"
    python3 "$KIT/brand/build.py" "$BRAND" --out "$TARGET/brand" --raster >/dev/null || {
        echo "brand non generato: vedi l'errore di build.py" >&2; exit 1; }
    # il template carica il brand dopo base.css, così i ruoli bianchi vincono
    sed -i.bak 's|<link rel="stylesheet" href="tokens.css">|&\n<link rel="stylesheet" href="brand/brand.css">|' \
        "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"
    # il logo prende il posto del nome prodotto nell'header della pagina demo
    nome=$(python3 -c "import json;print(json.load(open('$BRAND')).get('name',''))")
    sed -i.bak "s|<strong>deploy</strong>|<span class=\"ui-brand-logo\" role=\"img\" aria-label=\"$nome\"></span>|" \
        "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"
    # favicon brandizzata: SVG per i browser moderni, PNG per il resto
    sed -i.bak 's|<title>|<link rel="icon" href="brand/assets/favicon.svg">\n<link rel="apple-touch-icon" href="brand/assets/apple-touch-icon-180.png">\n<title>|' \
        "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"
    # adattatore per il framework scelto: brandizza anche i suoi componenti
    if [ -f "$TARGET/brand/adapters/$BASE.css" ]; then
        sed -i.bak "s|<link rel=\"stylesheet\" href=\"brand/brand.css\">|&\n<link rel=\"stylesheet\" href=\"brand/adapters/$BASE.css\">|" \
            "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"
    fi
    BRAND_LINK='
  <link rel="stylesheet" href="ui/brand/brand.css">'
fi

cat <<EOF

Kit installato in $TARGET (base: $BASE)

Nel <head> della pagina, in questo ordine:

  <link rel="stylesheet" href="ui/vendor/$VENDOR">
  <link rel="stylesheet" href="ui/tokens.css">${BRAND_LINK}
  <link rel="stylesheet" href="ui/base.css">

Parti da $TARGET/dashboard.html (layout: $LAYOUT): è una pagina completa e già conforme.
Gli altri impaginati sono in $TARGET/layouts/.
Le regole stanno in $DEST/DESIGN.md (da leggere prima di scrivere codice).
EOF

if [ -n "$BRAND" ]; then
    cat <<EOF

Brand: $(python3 -c "import json,sys;print(json.load(open('$BRAND')).get('name',''))")
  $TARGET/brand/brand.css        override dei token
  $TARGET/brand/assets/          logo.svg, logo-mono.svg, mark.svg, favicon.svg, sprite.svg
  $TARGET/brand/contrast.md      rapporti WCAG misurati

Le icone brand si usano come le altre: <use href="ui/brand/assets/sprite.svg#i-brand-lettera">
EOF
fi

cat <<EOF

Nota: le icone usano <use href="ui/icons/tabler-sprite.svg#i-nome">. Se apri il
file con file:// e non compaiono, servi la cartella via http o inlina lo sprite.
EOF
