---
id: 13
title: "Probe ssh del Mac senza export PATH: falsi negativi sui tool installati"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.local/share/chezmoi (script probe di sync-doctor)", "~/.agents/memory/MEMORY.md (voce PATH Mac)"]
siblings_checked: "checked — instance-specific, no propagation: il gap è nel mio uso e nei probe ssh di sistema, non in una skill della famiglia"
area: "procedure di probing remoto"
date: 2026-12-13
session_context: "verifica sincronizzazione vault Obsidian tra Linux e Mac (2026-12-13)"
resolved: 2026-12-14
resolution: "verifica completata in questa review: regola già portata da entrambi i target_file (voce L1 Mac bash 3.2 e PATH + blocco AGENTS.md globale); probe ssh di sync-doctor (riga 144) usa solo git nel comando remoto e git risolve nel PATH di default del Mac (env -i check: /usr/bin/git) → nessun falsi-RED in sync-doctor; il falsativo resta per tool homebrew-only (git-lfs) — fix strutturale opzionale sshd SetEnv PATH lasciato a decisione utente nel record"
commands_verified: "run: ssh -o RemoteCommand=none frankel@macbook-frankel 'git lfs ls-files' → \"git: 'lfs' is not a git command\"; run: stesso comando con export PATH=/opt/homebrew/bin → \"git-lfs gia presente\", 12 puntatori. Entrambi 2026-12-13."
---

**Issue:** Primo probe del Mac via ssh non-interattivo senza `export PATH="/opt/homebrew/bin:$PATH"`: `git-lfs` è risultato mancante ("git: 'lfs' is not a git command") pur essendo installato, e per poco non lo reinstallavo. La regola è già documentata in memoria L1 ("Mac: bash 3.2 e PATH — ~/Library/Python/3.14/bin e /opt/homebrew/bin non sono nel PATH via ssh") e nel AGENTS.md globale: protezione scritta e caricata in contesto, violata al primo uso della sessione, senza correzione utente (autocorretta al probe successivo).

**Suggested improvement:** Ogni probe ssh del Mac parte con `export PATH="/opt/homebrew/bin:$PATH"` (o invoca i binari con path assoluto). Da verificare se i probe ssh di sync-doctor (cross-check Mac orario) esportano già PATH: se no, sono possibili falsi RED sullo stato di git-sync/gitleaks del Mac.

**Principle:** Prima di dichiarare mancante un tool su un host remoto, verifica l'ambiente del probe (PATH della shell non interattiva): il falsativo è del mezzo, non del target.
