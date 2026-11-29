#!/usr/bin/env bash
# install.sh — copia il kit UI nella cartella di un progetto.
#
#   install.sh <base> <destinazione> [--force]
#
#   base: pico | tabler | franken
#   destinazione: la cartella del progetto (relativa o assoluta); viene creata
#                 se manca, e il kit finisce in <destinazione>/ui/
#
# Niente sovrascritture silenziose: se un file esiste già, lo segnala e va
# rilanciato con --force (utile per aggiornare base.css dopo un cambio del kit).
set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
    sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 2
}

[ $# -ge 2 ] || usage
BASE="$1"
DEST="$2"
FORCE=0
[ "${3:-}" = "--force" ] && FORCE=1

case "$BASE" in
    pico)    VENDOR="pico.min.css" ;;
    tabler)  VENDOR="tabler.min.css" ;;
    franken) VENDOR="franken-core.min.css" ;;
    *) echo "base sconosciuta: $BASE (pico|tabler|franken)" >&2; exit 2 ;;
esac

[ -f "$KIT/bases/$VENDOR" ] || { echo "manca $KIT/bases/$VENDOR" >&2; exit 1; }
[ -f "$KIT/tokens/tokens.css" ] || python3 "$KIT/tokens/build.py" >/dev/null

TARGET="$DEST/ui"
if [ -d "$TARGET" ] && [ "$FORCE" -ne 1 ]; then
    echo "esiste già: $TARGET" >&2
    echo "rilancia con --force per aggiornare, oppure indica un'altra destinazione" >&2
    exit 1
fi

mkdir -p "$TARGET"/{vendor,fonts,icons}
cp "$KIT/bases/$VENDOR"                 "$TARGET/vendor/$VENDOR"
cp "$KIT/tokens/tokens.css"             "$TARGET/tokens.css"
cp "$KIT/tokens/base.json"              "$TARGET/tokens.base.json"
cp "$KIT/tokens/semantic.json"          "$TARGET/tokens.semantic.json"
cp "$KIT/tokens/build.py"               "$TARGET/tokens.build.py"
cp "$KIT/tokens/tokens.tailwind.css"    "$TARGET/tokens.tailwind.css"
cp "$KIT/base.css"                      "$TARGET/base.css"
cp "$KIT/fonts/inter-var.woff2"         "$TARGET/fonts/"
cp "$KIT/fonts/jetbrains-mono-var.woff2" "$TARGET/fonts/"
cp "$KIT/fonts/LICENSE-OFL.txt"         "$TARGET/fonts/"
cp "$KIT/icons/tabler-sprite.svg"       "$TARGET/icons/"
cp "$KIT/templates/dashboard.html"      "$TARGET/dashboard.html"
# Il template nasce su Pico: allinea il <link> alla base scelta.
sed -i.bak "s|vendor/pico.min.css|vendor/$VENDOR|" "$TARGET/dashboard.html" && rm -f "$TARGET/dashboard.html.bak"
cp "$KIT/../skills/ui-internal/references/DESIGN.md"  "$DEST/DESIGN.md"

cat <<EOF

Kit installato in $TARGET (base: $BASE)

Nel <head> della pagina, in questo ordine:

  <link rel="stylesheet" href="ui/vendor/$VENDOR">
  <link rel="stylesheet" href="ui/tokens.css">
  <link rel="stylesheet" href="ui/base.css">

Parti da $TARGET/dashboard.html: è una pagina completa e già conforme.
Le regole stanno in $DEST/DESIGN.md (da leggere prima di scrivere codice).

Nota: le icone usano <use href="ui/icons/tabler-sprite.svg#i-nome">. Se apri il
file con file:// e non compaiono, servi la cartella via http o inlina lo sprite.
EOF
