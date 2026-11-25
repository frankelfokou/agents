#!/usr/bin/env bash
# convert.sh — converte file e cartelle in Markdown con markitdown.
#
# Uso:
#   convert.sh [-o cartella_output] <file-o-cartella>...
#
# Senza -o scrive il .md accanto al file di origine. Con -o mette tutti i .md
# nella cartella indicata, con il nome base originale. Non si ferma al primo
# errore: stampa OK o ERR per ogni file e termina con stato 1 se qualcuno fallisce.
set -euo pipefail

OUT=""
if [ "${1:-}" = "-o" ]; then
  [ $# -ge 3 ] || { echo "Uso: $0 [-o cartella_output] <file-o-cartella>..." >&2; exit 2; }
  OUT="$2"
  shift 2
fi

[ $# -ge 1 ] || { echo "Uso: $0 [-o cartella_output] <file-o-cartella>..." >&2; exit 2; }

if ! command -v markitdown >/dev/null 2>&1; then
  echo "markitdown non trovato. Installa con: python3 -m pip install --user --break-system-packages 'markitdown[all]'" >&2
  exit 1
fi

files=()
for arg in "$@"; do
  if [ -d "$arg" ]; then
    while IFS= read -r -d '' f; do files+=("$f"); done < <(find "$arg" -type f ! -name '.*' -print0)
  elif [ -f "$arg" ]; then
    files+=("$arg")
  else
    echo "Salto (non esiste): $arg" >&2
  fi
done

[ ${#files[@]} -gt 0 ] || { echo "Nessun file da convertire." >&2; exit 1; }

fail=0
seen=" "
for f in "${files[@]}"; do
  base="$(basename "$f")"
  dest_dir="${OUT:-$(dirname "$f")}"
  dest="$dest_dir/${base%.*}.md"
  # Omonimi (es. report.docx e report.pdf nella stessa cartella): il secondo
  # prende il nome con l'estensione, per non sovrascrivere il primo.
  case "$seen" in
    *" $dest "*) dest="$dest_dir/${base%.*}.${base##*.}.md" ;;
  esac
  seen="$seen$dest "
  mkdir -p "$dest_dir"
  if markitdown "$f" -o "$dest" 2>/dev/null; then
    echo "OK  $f -> $dest"
  else
    echo "ERR $f" >&2
    fail=1
  fi
done

exit $fail
