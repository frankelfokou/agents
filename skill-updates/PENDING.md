# PENDING — staged updates in attesa di install

## Riconciliazione review schedulata — 2026-12-28 (scheduled-autonomous, record `reviews/2026-12-28/REVIEW.md`)

Tutte le voci precedenti sono rimosse dopo la riconciliazione: 4 copie skill
(`diagrams` 12-11; `dashboards`, `datadog`, `superproductivity` 12-21) = (a)
IDENTICAL al live; 6 patch `_target-files/` = (b) applicate o superate (Hunk 1
PATH e Hunk 3 ricorrenza di `sync-doctor` presenti nel live; Hunk 2 pausa
sostituito da `PAUSE_GRACE_MIN`; `AGENTS.md`, `builder.md`, `planner.md`,
`opencode-model-autoswitch` presenti). Storico in
`reviews/2026-12-21-scheduled/REVIEW.md` e nella sezione «Chiusura decisioni
pendenti» del manifest precedente.

## ESCALATION.md (state-file patch, osservazione 0030) — 2026-12-28

- **Producer:** review schedulata 2026-12-28 (`weekly-skill-review.timer`,
  sessione `Defaul_Opencode_Project`, scheduled-autonomous); osservazione 0030
  (routed da `~/.agents/tools/sync-doctor` a
  `~/.local/state/sync-doctor/ESCALATION.md`).
- **Per-change:** aggiunto il paragrafo «**Limite della sonda (`d'`)**» in coda
  alla sezione «Difetto del check — FIX APPLICATO»: la sonda `git fetch` è vera
  solo a rete già guarita, quindi `d'` filtra i falsi positivi non i rossi
  genuini; separazione dei costi fra fallback DNS pubblico (opzione **b**,
  applicata il 27/12, riduce i burst) e `d'` (riduce le sessioni sui rossi
  falsi residui); correzione della lettera (`b`, non `a`, secondo la tabella
  26/12).
- **Live path facts:** `~/.local/state/sync-doctor/ESCALATION.md` — 9514 byte,
  sha256 `257a836d06e95bceab31556b71ac2e669e43a475b0cb282530f81e12c84735cc`,
  regular file (non symlink), resolved
  `/home/frankel/.local/state/sync-doctor/ESCALATION.md`.
- **Expected result:** 10261 byte, sha256
  `61ed1998bbc88a98c5a489d9babf3c851cc550dd9a0604e48634a0090ce3b691` (file
  intero in `_target-files/ESCALATION.md.changed`).
- **Verifica:** `stage-patch.sh` → STAGED (11 added, 0 removed; nessun heading
  ripetuto); `patch --dry-run -u` su copia del live → checking file OK.
- **Regression:** nessuna osservazione passata cita `ESCALATION.md`: 0
  re-checked, 0 handled worse.
- **depends_on_unverified:** none.
- **Install:**
  `patch -u ~/.local/state/sync-doctor/ESCALATION.md -i ~/.agents/skill-updates/2026-12-28/_target-files/ESCALATION.md.patch`
  (oppure copia `_target-files/ESCALATION.md.changed` dopo aver verificato
  l'hash live sopra) e verifica sha256 finale
  `61ed1998bbc88a98c5a489d9babf3c851cc550dd9a0604e48634a0090ce3b691`.
  Il file vive in una state dir non-git: nessuna pausa Syncthing.
