---
id: 33
title: "Conflitti ricorrenti delle automazioni non promossi a sessione Unread senza richiesta utente"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/pending-session", "~/.agents/tools/sync-doctor"]
siblings_checked: "checked — nessuna famiglia di skill applicabile: il difetto sta nel percorso di escalation degli strumenti di automazione (pending-session / sync-doctor), non in una skill installata"
area: "escalation automatica dei conflitti di sincronizzazione e schedulazione"
date: 2026-12-28
session_context: "verifica dei conflitti sulle automazioni di sistema Mac/Linux del 2026-12-28"
parked_until:
resolved: 2026-12-28
resolution: "policy utente applicata: ~/.agents/tools/sync-doctor apre sempre headless flash su RED e, solo se l'agente scrive ESCALATION.md nel run, chiama ~/.agents/tools/pending-session --open --escalation (dedup sha256 in unread-escalation.sha); pending-session ha nuovo flag --escalation + launch_unread unica; 16/16 test_sync_doctor + 4/4 test_pending_session verdi; annesso aggiornato (331/0); memoria globale L1 acb696d1e59081cc"
reference:
commands_verified: "~/.agents/tools/pending-session --check -> nessuna decisione parked; grep -n 'pending-session' ~/.local/state/weekly-skill-review.log -> 1 riga per host (nessuna sessione aperta); sqlite3 session_v2 su ~/.local/share/opencode/opencode.db -> 0 righe con titolo 'Decisioni skill parked'; git -C ~/Documents/automazioni-sistema submodule status -> 7b22e13 Linux vs 6af4226 Mac"
---

**Issue:** L'utente ha dovuto chiedere esplicitamente il controllo dei conflitti: due contese ricorrenti e documentate (ping-pong del puntatore del submodule `rclone-automation-suite` in `automazioni-sistema` dal 27/12, collisione di `weekly-skill-review` Mon 09:00 su Mac e Linux dal 14/12) non sono state promosse né a sessione «Unread» né a `ESCALATION.md`. Solo il branch `git-sync/*` di `~/.agents` è stato rilevato e riparato in autonomia da `sync-doctor`. `pending-session --open` si attiva solo su osservazioni `status: parked` con `parked_until`, e `sync-doctor` controlla `~/.agents`, Syncthing e mem-sync ma non il divergere dei puntatori submodule né le finestre di timer sovrapposte fra le due macchine.

**Suggested improvement:** Aggiungere alla parte deterministica di `sync-doctor` (o a una chiamata della review settimanale) il rilevamento del ping-pong dei puntatori submodule e delle finestre di schedulazione duplicate fra Mac e Linux, e promuovere il rilievo a sessione non archiviata/Unread tramite `pending-session` (o registrando un'osservazione `parked` con `parked_until`), invece di contare sulla domanda spontanea dell'utente.

**Principle:** Un'automazione di sorveglianza che conosce una contesa ricorrente deve portarla nel canale di attenzione dell'utente senza pretendere che l'utente la sospetti; un report «verde» che lascia fuori una divergenza nota è un falso segnale di salute.
