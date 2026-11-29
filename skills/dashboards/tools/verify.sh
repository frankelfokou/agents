export LC_ALL=C
# Interprete: su macOS i pacchetti stanno nel 3.14, quindi PYTHON=... esplicito
PY="${PYTHON:-python3}"   # EPOCHREALTIME usa il separatore decimale della locale: senza questo, awk legge 0
#!/usr/bin/env bash
# verify.sh - avvia ogni tier, verifica che risponda 200 e riporta i tempi.
# Uso: bash verify.sh [t0|t1|t2|t3|all]
set -uo pipefail

TIERS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../tiers" && pwd)"
OUT="${TMPDIR:-/tmp}/dash-verify"
mkdir -p "$OUT"
PIDS=()
ROWS=()

cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null; done; wait 2>/dev/null; }
trap cleanup EXIT

fsize() { wc -c < "$1" | tr -d ' '; }

now_ms() { "$PY" -c 'import time; print(int(time.time()*1000))'; }

free_port() {
  python3 - <<'PY'
import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()
PY
}

# attende un 200 e stampa i millisecondi (0 = timeout)
wait200() {
  local url="$1" max="${2:-40}" i=0 start; start=$(now_ms)
  while (( i < max )); do
    if [[ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 "$url" 2>/dev/null)" == "200" ]]; then
      echo $(( $(now_ms) - start ))
      return 0
    fi
    sleep 0.25; i=$((i+1))
  done
  echo 0; return 1
}

serve_dir() {  # $1=dir -> stampa il tempo al primo 200
  local dir="$1" port; port=$(free_port)
  "$PY" -m http.server "$port" --bind 127.0.0.1 --directory "$dir" >/dev/null 2>&1 &
  PIDS+=($!)
  wait200 "http://127.0.0.1:$port/"
}

jget() { "$PY" -c "import json,sys;d=json.load(open(sys.argv[1]));print(d$2)" "$1" "$2" 2>/dev/null || echo "?"; }

run_t0() {
  local size ms badge
  size=$(fsize "$TIERS/t0-static/index.html")
  ms=$(serve_dir "$TIERS/t0-static")
  badge="🔴"; [[ "$ms" -gt 0 ]] && badge="🟢"
  ROWS+=("$badge|T0 statico HTML|$size B|${ms} ms|0 dipendenze Python, dati via fetch")
  echo "t0 fatto: ${ms} ms" >&2
}

run_t1() {
  local start ok size rows ms data ok_ms port; start=$(now_ms)
  ( cd "$TIERS/t1-duckdb" && "$PY" export.py > "$OUT/t1.txt" 2>&1 ); ok=$?
  ok_ms=$(( $(now_ms) - start ))
  size=0; rows=0
  if [[ -f "$TIERS/t1-duckdb/data.json" ]]; then
    size=$(fsize "$TIERS/t1-duckdb/data.json"); rows=$(jget "$TIERS/t1-duckdb/data.json" "['meta']['rows']")
  fi
  port=$(free_port)
  "$PY" -m http.server "$port" --bind 127.0.0.1 --directory "$TIERS/t1-duckdb" >/dev/null 2>&1 &
  PIDS+=($!)
  ms=$(wait200 "http://127.0.0.1:$port/")
  data=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 "http://127.0.0.1:$port/data.json")
  local badge="🔴"; [[ $ok -eq 0 && "$ms" -gt 0 && "$data" == "200" ]] && badge="🟢"
  ROWS+=("$badge|T1 DuckDB → JSON|$size B|${ms} ms|${rows} righe · export ${ok_ms} ms · data.json $data")
  echo "t1 fatto: export ${ok_ms} ms, pagina ${ms} ms" >&2
}

run_t2() {
  local port ms export_ok size badge
  port=$(free_port)
  ( cd "$TIERS/t2-marimo" && exec marimo run app.py --headless -p "$port" --no-token ) \
    > "$OUT/t2.log" 2>&1 &
  PIDS+=($!)
  ms=$(wait200 "http://127.0.0.1:$port/")
  ( cd "$TIERS/t2-marimo" && marimo export html app.py -o "$OUT/t2.html" > "$OUT/t2-export.log" 2>&1 )
  export_ok=$?
  size=$(fsize "$OUT/t2.html" 2>/dev/null || echo 0)
  badge="🔴"; [[ "$ms" -gt 0 && $export_ok -eq 0 ]] && badge="🟢"
  ROWS+=("$badge|T2 marimo|$size B|${ms} ms|celle eseguite: $([[ $export_ok -eq 0 ]] && echo ok || echo errore)")
  echo "t2 fatto: ${ms} ms, export $([[ $export_ok -eq 0 ]] && echo ok || echo ko)" >&2
}

run_t3() {
  local port ms size badge cache
  port=$(free_port)
  ( cd "$TIERS/t3-streamlit" && exec streamlit run app.py --server.headless true \
      --server.port "$port" --server.address 127.0.0.1 --browser.gatherUsageStats false ) \
    > "$OUT/t3.log" 2>&1 &
  PIDS+=($!)
  ms=$(wait200 "http://127.0.0.1:$port/")
  size=$(wc -c < "$OUT/t3.log")
  badge="🔴"; [[ "$ms" -gt 0 ]] && badge="🟢"
  cache="assente"; [[ -d "$TIERS/t3-streamlit/.cache" ]] && cache="$(ls "$TIERS/t3-streamlit/.cache" | wc -l) file"
  ROWS+=("$badge|T3 streamlit|${size} B log|${ms} ms|cache: $cache")
  echo "t3 fatto: ${ms} ms" >&2
}

case "${1:-all}" in
  t0) run_t0 ;;
  t1) run_t1 ;;
  t2) run_t2 ;;
  t3) run_t3 ;;
  all) run_t0; run_t1; run_t2; run_t3 ;;
  *) echo "uso: $0 [t0|t1|t2|t3|all]"; exit 2 ;;
esac

printf '\n%s\n' "esito tier                  peso      primo 200  note"
printf '%s\n' "---------------------------------------------------------------"
for r in "${ROWS[@]}"; do
  IFS='|' read -r badge name size ms note <<< "$r"
  printf '%-5s %-20s %-9s %-10s %s\n' "$badge" "$name" "$size" "$ms" "$note"
done
