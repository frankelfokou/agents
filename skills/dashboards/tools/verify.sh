#!/usr/bin/env bash
# verify.sh - prova i quattro tier e stampa un riepilogo.
# Uso: bash verify.sh [t0|t1|t2|t3|all]
set -uo pipefail

TIERS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../tiers" && pwd)"
OUT="${TMPDIR:-/tmp}/dash-verify"
mkdir -p "$OUT"
PORT=8791
PIDS=()
ROWS=()

cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null; done; }
trap cleanup EXIT

# attende una URL e restituisce i millisecondi trascorsi (0 se fallisce)
wait200() {
  local url="$1" start=$EPOCHREALTIME max=${2:-40} i=0
  while (( i < max )); do
    if curl -sf -o /dev/null --max-time 2 "$url"; then
      awk -v a="$start" -v b="$EPOCHREALTIME" 'BEGIN{printf "%d", (b-a)*1000}'
      return 0
    fi
    sleep 0.25; i=$((i+1))
  done
  echo 0; return 1
}

# serve una directory e misura il tempo al primo 200
serve_dir() {
  local dir="$1" port="$2"
  ( cd "$dir" && python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 ) &
  PIDS+=($!)
  wait200 "http://127.0.0.1:$port/"
}

json_field() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))" "$1" "$2" 2>/dev/null || echo "?"; }

run_t0() {
  local port=$PORT ms size
  size=$(stat -c%s "$TIERS_DIR/t0-static/index.html")
  ms=$(serve_dir "$TIERS_DIR/t0-static" "$port")
  local badge="🔴"; [[ "$ms" -gt 0 ]] && badge="🟢"
  ROWS+=("$badge|T0 statico HTML|${size} B|${ms} ms|0 dipendenze Python")
}

run_t1() {
  local port=$PORT start=$EPOCHREALTIME ms_q
  ( cd "$TIERS_DIR/t1-duckdb" && python3 export.py > "$OUT/t1.txt" 2>&1 )
  local ok=$?
  ms_q=$(( (${EPOCHREALTIME/./}-${start/./})/1000 ))
  local size=0 rows=0
  [[ -f "$TIERS_DIR/t1-duckdb/data.json" ]] && size=$(stat -c%s "$TIERS_DIR/t1-duckdb/data.json")
  [[ -f "$TIERS_DIR/t1-duckdb/data.json" ]] && rows=$(json_field "$TIERS_DIR/t1-duckdb/data.json" "d['meta']['rows']")
  local ms; ms=$(serve_dir "$TIERS_DIR/t1-duckdb" "$port")
  local data_ok; data_ok=$(curl -sf -o /dev/null -w "%{http_code}" "http://127.0.0.1:$port/data.json")
  local badge="🔴"; [[ $ok -eq 0 && "$ms" -gt 0 && "$data_ok" = "200" ]] && badge="🟢"
  ROWS+=("$badge|T1 DuckDB → JSON|${size} B|${ms} ms|${rows} righe · export ${ms_q} ms")
}

run_t2() {
  local port=$((PORT+1)) ms
  ( cd "$TIERS_DIR/t2-marimo" && marimo run app.py --headless -p "$port" --no-token \
      > "$OUT/t2.log" 2>&1 ) &
  PIDS+=($!)
  ms=$(wait200 "http://127.0.0.1:$port/")
  # export html esegue tutte le celle: se una fallisce, l'exit code lo dice
  ( cd "$TIERS_DIR/t2-marimo" && marimo export html app.py -o "$OUT/t2.html" \
      > "$OUT/t2-export.log" 2>&1 )
  local cells_ok=$?
  local badge="🔴"; [[ "$ms" -gt 0 && $cells_ok -eq 0 ]] && badge="🟢"
  ROWS+=("$badge|T2 marimo|$(( $(stat -c%s "$OUT/t2.html" 2>/dev/null || echo 0) )) B|${ms} ms|celle eseguite: $([[ $cells_ok -eq 0 ]] && echo ok || echo errore)")
}

run_t3() {
  local port=$((PORT+2)) ms
  ( cd "$TIERS_DIR/t3-streamlit" && streamlit run app.py --server.headless true \
      --server.port "$port" --server.address 127.0.0.1 --browser.gatherUsageStats false \
      > "$OUT/t3.log" 2>&1 ) &
  PIDS+=($!)
  ms=$(wait200 "http://127.0.0.1:$port/")
  local badge="🔴"; [[ "$ms" -gt 0 ]] && badge="🟢"
  local cache="assente"; [[ -d "$TIERS_DIR/t3-streamlit/.cache" ]] && cache="$(ls "$TIERS_DIR/t3-streamlit/.cache" | wc -l) file"
  ROWS+=("$badge|T3 streamlit|—|${ms} ms|cache: $cache")
}

which_tier="${1:-all}"
case "$which_tier" in
  t0) run_t0 ;;
  t1) run_t1 ;;
  t2) run_t2 ;;
  t3) run_t3 ;;
  all) run_t0; PORT=$((PORT+3)); run_t1; run_t2; run_t3 ;;
  *) echo "uso: $0 [t0|t1|t2|t3|all]"; exit 2 ;;
esac

printf '\n%s\n' "esito        tier                    peso        primo 200   note"
printf '%s\n' "--------------------------------------------------------------------------"
for r in "${ROWS[@]}"; do
  IFS='|' read -r badge name size ms note <<< "$r"
  printf '%-8s %-6s %-11s %-11s %-10s %s\n' "$badge" "" "$name" "$size" "$ms" "$note"
done
