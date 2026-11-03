#!/usr/bin/env bash
# link-agents.sh — crea il symlink .agents in modo cross-platform (Fedora + macOS)
# e si auto-installa in ~/.local/bin per essere eseguibile da ovunque.
#
# Uso:
#   link-agents                 # crea ./.agents -> sorgente
#   link-agents .               # idem (se DEST è una directory reale, crea il link DENTRO di essa)
#   link-agents /tmp/foo        # se /tmp/foo è una dir -> /tmp/foo/.agents; altrimenti symlink chiamato /tmp/foo
#   link-agents .agents         # crea ./symlink chiamato .agents
#
# Note:
#   - GNU ln supporta -h, BSD ln NO. Usiamo solo -sfn (portabile su entrambi).
#   - Non cancella mai directory reali: se DEST esiste ed è una dir non-symlink,
#     crea il link *dentro* di essa con nome .agents.
set -euo pipefail

# ------------------------------------------------------------------
# 1. AUTO-INSTALLAZIONE in ~/.local/bin
# ------------------------------------------------------------------
SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
BIN_DIR="$HOME/.local/bin"
INSTALL_NAME="link-agents"

if [ "$SELF" != "$BIN_DIR/$INSTALL_NAME" ]; then
  mkdir -p "$BIN_DIR"
  cp "$SELF" "$BIN_DIR/$INSTALL_NAME"
  chmod +x "$BIN_DIR/$INSTALL_NAME"
  echo "Installato in: $BIN_DIR/$INSTALL_NAME"

  case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *)
      echo ""
      echo "ATTENZIONE: $BIN_DIR non è nel tuo PATH."
      echo "Aggiungi questa riga al tuo ~/.bashrc (o ~/.zshrc):"
      echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
      echo ""
      ;;
  esac
fi

# ------------------------------------------------------------------
# 2. RISOLUZIONE SORGENTE IN BASE ALL'OS
# ------------------------------------------------------------------
OS="$(uname -s)"
case "$OS" in
  Darwin) SRC="/Users/frankel/.agents" ;;
  Linux)  SRC="/home/frankel/.agents" ;;
  *) echo "OS non supportato: $OS" >&2; exit 1 ;;
esac

if [ ! -e "$SRC" ]; then
  echo "ERRORE: sorgente non trovata: $SRC" >&2
  exit 1
fi

# ------------------------------------------------------------------
# 3. RISOLUZIONE DESTINAZIONE
# ------------------------------------------------------------------
DEST="${1:-.agents}"

# Se DEST è una directory reale (non symlink), crea il link DENTRO di essa.
# Es: `link-agents .` -> ./.agents ;  `link-agents /tmp/foo` -> /tmp/foo/.agents
if [ -d "$DEST" ] && [ ! -L "$DEST" ]; then
  DEST="$DEST/.agents"
fi

# Rimuove un eventuale symlink esistente (solo se è un symlink!)
if [ -L "$DEST" ]; then
  rm -f "$DEST"
elif [ -e "$DEST" ]; then
  echo "ERRORE: '$DEST' esiste e non è un symlink. Abortisco." >&2
  exit 1
fi

# Crea il link (portabile: -sfn, mai -h)
ln -sfn "$SRC" "$DEST"

echo "OK: $DEST -> $SRC"
readlink "$DEST"

