---
id: 24
title: "sync-doctor: check pause rosso senza misura di eta, falso RED su sessione al lavoro"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/sync-doctor"]
siblings_checked: "checked — registro famiglie (skill-families.md) letto: nessuna skill coinvolta (tool utente, non skill); same-target sibling obs 22 (recidiva nel prompt) esclusa: regola e difetto diversi (eta della pausa vs recidiva portata al turno)"
area: "check pause syncthing del guardiano orario (riga 218)"
date: 2026-12-20
session_context: "run RED=1 delle 18:02:06, quinta sessione sync-doctor oggi; RED pause-race autorisolto, nessuna riparazione fisica"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/sync-doctor.patch (interactive review 2026-12-21); not installed; staged recommended option (b), human decision still open"
commands_verified: "run journalctl --user -u syncthing -> Paused folder 18:01:40, Unpaused 18:03:09; run syncthing cli config folders chezmoi-sync paused get -> false (hub) e false (Mac via ssh, rc=0); run grep -n 'IN PAUSA' ~/.agents/tools/sync-doctor -> riga 218: case (true) red incondizionato su paused=true, nessuna lettura di eta"
reference: "/home/frankel/.local/state/sync-doctor/ESCALATION.md (run 18:02:06, sezione check v4 con opzioni a-c)"
next_actor:
use_evidence:
escalated:
---

**Issue:** La run oraria 18:02:06 ha marcato RED «syncthing: chezmoi-sync IN PAUSA da troppo tempo» su una pausa di 26 secondi: evento journal `Paused folder` h18:01:40, aperto da una sessione legittima che editava il sorgente chezmoi col protocollo pausa→edit→ripresa (file scritti 18:01–18:02:15, ripresa h18:03:09, 63 s dopo il check). Il check (riga 218) è red incondizionato su `paused=true` e non misura l'età dell'evento: ogni sessione che edita `~/.local/share/chezmoi` incrociando il giro orario (:02) brucia una sessione headless di diagnosi per una voce autorisolvente. Caso 2026-12-20: una sessione spesa interamente a verificare che non c'era nulla da riparare.

**Suggested improvement:** Nel check v4 discriminare l'età prima del red: opzione (a) RED solo se l'evento `Paused folder` nel journal è più vecchio di N min (NOT 10), con degradamento al comportamento attuale su Mac (niente journalctl); opzione (b) RED solo se anche la run oraria precedente aveva `paused=true` (stamp file di stato fra le run: «da troppo tempo» = oltre l'ora, indipendente da piattaforma); opzione (c) accettare il costo. Le tre opzioni con raccomandazione (b) sono già in ESCALATION.md run 18:02:02 — decisione umana, non patch inline: il check gira su entrambe le macchine e il tool non ha suite di test.

**Principle:** Un check di guardia che accende un rosso sul solo stato presente, senza misurarne l'età, trasforma ogni finestra transitoria legittima in un allarme, e la diagnosi di quell'allarme costa ciò che un timestamp nel check avrebbe detto gratis. «Da troppo tempo» è un'affermazione di durata: il check deve misurarla, non dichiararla.
