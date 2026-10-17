#!/usr/bin/env bash
# Hook condiviso: verifica che i file Markdown non contengano link relativi rotti.
# Uso: ./check-link-markdown.sh [file...]
# Exit 0 = ok, 1 = link rotti trovati.

set -uo pipefail

status=0

for file in "$@"; do
  [ -f "$file" ] || continue
  dir=$(dirname "$file")

  # Estrae i target dei link Markdown relativi, inclusi quelli tra parentesi angolari
  # (es. [testo](<percorso con spazi.png>)). Esclude http, mailto e ancore.
  targets=$(grep -oE '\]\(<[^>]+>\)|\]\([^)]+\)' "$file" 2>/dev/null \
    | sed -E 's/^\]\(<//; s/>\)$//; s/^\]\(//; s/\)$//' || true)

  while IFS= read -r target; do
    [ -z "$target" ] && continue
    case "$target" in
      http*|mailto:*|\#*) continue ;;
    esac
    # Rimuove eventuale ancora finale
    path="${target%%#*}"
    [ -z "$path" ] && continue
    if [ ! -e "$dir/$path" ]; then
      echo "LINK ROTTO: $file -> $target"
      status=1
    fi
  done <<< "$targets"
done

exit $status
