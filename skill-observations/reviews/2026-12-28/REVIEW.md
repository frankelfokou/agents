# Weekly Skill Review Complete — 2026-12-28

Modalità scheduled-autonomous, workspace `/Users/frankel/.agents` (Mac), skill `task-observer` v3.16.4.

Updated skills (0 observations, 0 principles applied — 2 gate-only staged fixes):

**hallmark** — frontmatter `argument-hint` spostato sotto `metadata:` per il gate 4 del validatore; nessuna osservazione.

**shadcn** — frontmatter `user-invocable: false` spostato sotto `metadata:` come stringa; nessuna osservazione.

**[workspace file written directly]** — `skill-updates/PENDING.md` (riconciliazione voci installate + 2 nuove voci), `skill-observations/activation-tiers.txt` (regression check), `observation-log/0030-*.md` e `0032-*.md` (solo `status`, `resolved`, `resolution`).

### Observations Actioned

- observation 0030 — "sync-doctor: la sonda d' non distingue il rosso genuino dal falso, e l'opzione a noleggiarla come se lo facesse" — già applicata dalla sessione 2026-12-27 in `~/.local/state/sync-doctor/ESCALATION.md`; riroutata da `~/.agents/tools/sync-doctor` (che non contiene la raccomandazione a–d/d′).
- observation 0032 — "nmcli: tre letture diverse del DNS, una sola giusta (device show / con show / resolvectl)" — già applicata dalla sessione 2026-12-27 in `private_executable_dns-fallback` (lettura effettiva via `resolvectl`, `con up` dopo `con modify`, `resolver_alive()` prima del primario; suite 80/80).

[corrected on apply: none]

### Yield

Dal 2026-12-21: 2 scritte, 2 actioned (questa run), 0 declined, 0 superseded, 0 parked, 0 unconfirmed.

### Family coherence

Nessuna osservazione multi-skill in coda. Drift audit (cadenza mensile, ultimo 12-14): nessun gap — le 4 righe di routing L1 (`mem:14c2481578f189cd`, `mem:8c46f4941ad8c1b8`, `mem:70dabbca8f6c9aeb`) e `ui-kit/DESIGN.md` sono presenti, `Visualizzazione codebase come default` in AGENTS.md e il plugin `codebase-map.ts` sono presenti; la regola `visuals` è nei payload che producono immagini in chat (visuals, mermaid, diagram-design), gli altri membri la ricevono tramite L1 e skill `visuals` → nessuna modifica. 0 osservazioni loggate senza sibling check.

### Published skills

Nessuna skill pubblicata nella coda; nessun confronto di versione.

### Parked

Nessuna (le 3 del 12-21 — 0011, 0012, 0016 — furono risolte il 12-27 con decisione SÌ + `.pth`).

### Waiting for the user

Nessuna voce `escalated:` nelle osservazioni. Due finding di integrità fuori dalla coda delle osservazioni:

- Blocco di attivazione `~/.config/opencode/AGENTS.md` stamp v3.13.0 vs template v3.15.0: la riga del primo batch omette la stringa letterale `bash "<skill directory>/scripts/skill-load.sh" "[ABSOLUTE PATH]" task-observer` e l'`ls` esplicita, e manca `TASK_OBSERVER_ROLE=child`. Offrire il blocco v3.15.0; modifica nel sorgente chezmoi `private_AGENTS.md.tmpl`, non scritta in run autonoma.
- 4 copie staging già installate (stato (a)) restano su disco senza delete grant per il keep-two prune.

### Arrived during this run

Nessuna (Step 6 re-scan: 6 file prima e dopo, delta vuoto; duplicate-id check vuoto).

### Applied by default — object and it reverts

Nessuna osservazione applicata; i 2 bundle staged sono fix di gate e si annullano non installandoli. defaults of the previous review accepted: n/a (0/0 decisioni sostanziali non etichettate nella review 12-21, che era interattiva con approvazione «Approva tutte»).

### Unconfirmed

Nessuna (0030 e 0032 datate 2026-12-27, 1 giorno fa, chiuse come già applicate).

### Log integrity

- Duplicate ids: nessuno; `.id-floor` 32 ≥ massimo prefisso 32; nessun gap di id; header conformance 0/6.
- `skill:` names normalised: nessuna (0 qualificati, 0 bare); 0 riconciliazioni id.
- Inbox drain: inbox non letto — nessun `[RUN OUTPUT PATHS]` né `[FEEDBACK CHANNELS]` configurato in `~/.config/opencode/AGENTS.md`; run-output notes: 0 da 0 file; feedback channels: 0 da 0 canali.
- Validator sweep (Step 2): 29 skill category-(a) su 55 installate (26 in `.skill-lock.json` + harness); 5 FAIL iniziali → 3 `__pycache__` (docx, superproductivity, xlsx: 8 `.pyc` / 4 dirs, mtime 11-25/12-20, residui pre-fix) rimossi in base alla decisione utente 12-27 «pulizia di tutte le istanze raggiungibili», prevention `no_pycache.pth` verificata attiva su Mac 3.14 (`sys.dont_write_bytecode=True`); 2 FAIL residui (hallmark, shadcn: chiavi frontmatter Claude Code) staged e verificati verdi.
- Reconciliation gate: 3 bundle IDENTICAL (diagrams, datadog, superproductivity), dashboards uguale nel contenuto skill (3 differenze solo dati runtime/cache), 6 patch già applicate il 12-27 → tutte (a), voci rimosse dalla coda attiva in `PENDING.md`.
- Activation stamp lag v3.13.0 → v3.15.0 (dettaglio in Waiting for the user).
- Pairing `session-start-scan.sh --pairing 2026-12-21`: 23 day-label group(s), 17 UNPAIRED (scan senza riga 4-5 dal 12-21 al 12-28); questa sessione paired.

### Removed or proposed for removal

Nessuna regola rimossa o proposta per la rimozione. Le due chiavi top-level di hallmark/shadcn sono state spostate sotto `metadata:` **solo nella copia staged**, non nel live.

### Skipped (needs manual review)

Nessuno. Step 0 non applicabile (modalità scheduled, non fallback); tutti gli step 1–8 eseguiti.

2 bundles staged, 2 bundles presented
keep-two (as of 09:26): 0 copies pruned, 2 kept as uninstalled, 4 pending a grant
