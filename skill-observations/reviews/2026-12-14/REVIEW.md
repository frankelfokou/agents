# Weekly Skill Review Complete — 2026-12-14

Run schedulata (LaunchAgent `com.user.weekly-skill-review`, StartCalendarInterval
Mon 09:00, fired ~09:00; sessione `[Default_Opencode_Project]`, modello pro del
giorno, scheduled-autonomous). Workspace su questa macchina:
`/Users/frankel/.agents` — il prompt portava il path Linux
`/home/frankel/.agents` (difetto del draft, trovato e corretto: vedi Log
integrity). Completion check del task D3 (decision-list 2026-12-11): **questa
run ha raggiunto il workspace dal contesto del task e vi lascia record +
timestamp** — la registrazione schedulata è verificata working end-to-end.

Updated skills (1 osservazione actioned, 2 parked, 0 principi applicati —
13 attivi, nessuno nuovo o modificato):

**nessuna skill staged in questo round** — anchor `2026-12-14/` con solo
`ROUND.md` (pointer); le tre entry OPEN non richiedevano staging: due
parcheggiate su decisione utente (fase 3 escalation), una chiusa da
verifica read-only.

Workspace files scritti direttamente (owner: la review):
`scheduled-task-draft.md` (fix path machine-neutral), `review-started.txt`
(started → completed), `activation-tiers.txt` (verdetto prompt schedulato:
difetto trovato/corretto), `PENDING.md` (decisione diagrams + classe pycache),
`review-step1-list.txt` / `review-step6-list.txt`, `session-starts.log` (riga
4-5), `checkpoints.log` (flush finale), frontmatter di 0011/0012 (parked +
`parked_until` + `escalated:` fase 3) e 0013 (actioned: campi `resolved:`/
`resolution:` aggiunti — alla creazione omessi — poi via set-fields.sh).

### Observations Actioned

- #13 — probe ssh Mac senza export PATH — chiusa da verifica: la regola è già
  portata da entrambi i `target_file` (voce L1 "Mac: bash 3.2 e PATH" +
  blocco AGENTS.md globale, entrambi presenti e verificati in questa run);
  probe ssh di sync-doctor letto riga per riga (`tools/sync-doctor` riga 144):
  il comando remoto usa **solo `git`**, che risolve nel PATH di default del
  Mac (`env -i` check: `/usr/bin/git`) → nessun falsi-RED strutturale in
  sync-doctor. Il falsativo resta per tool homebrew-only (git-lfs): fix
  strutturale opzionale (sshd `SetEnv PATH` o `~/.ssh/environment` +
  `PermitUserEnvironment`) raccomandato nei prossimi passi — decisione utente.

corrected on apply: none.

### Yield

Ultima review: 2026-12-11. Questa run: 0 scritte, 1 actioned (13), 0 declined,
0 superseded, 2 parked (11, 12). Unconfirmed: 0 (#13 datata 2026-12-13, soglia
30 giorni lontana).

### Family coherence

- Coda mono-skill o `target_file`; `siblings_checked` non vuoto su tutte e 3;
  nessuna esclusione "assumed"; 0 osservazioni loggate senza sibling check.
- Drift audit eseguito (la libreria è cresciuta dall'ultima review → cadence
  scattata): 4/4 famiglie con anchor delle regole condivise presente — riga
  L1 "Tipo di presentazione" ×1; regole contrasto in visuals/SKILL.md ×5
  match; `ui-kit/DESIGN.md` presente; riga L1 "Mappa del codice" ×1 + plugin
  `codebase-map.ts` presente → **0 derive**.
- Skill nuova `code-review-and-quality` (dal 2026-12-12, commit frankengard
  0b654a4 00:47): non nel lock, no symlink, frontmatter senza source/author →
  (a) provvisoria (3 install-check: miss dichiarati, non prova di paternità);
  validatore OK; nessun sibling → nessuna famiglia da dichiarare.

### Published skills

none — nessuna skill pubblicata; nessun fetch upstream (vincolo esplicito
dell'utente, 12-11: review local-only). Principi starter deferiti #1/#2/#4
restano deferiti (condizione "prima skill pubblicata" non verificata).
Repeated-error rate: nessun confronto di versioni in questa run.

### Parked

- #11 — dashboards `__pycache__` — unparks when: the user answers (sì/no)
  alla pulizia della classe; tree Linux non verificabile da Mac (artefatti
  gitignored + ssh Mac→Linux non configurato).
- #12 — math-pdf-to-md `__pycache__` — stesso cluster, stessa condizione.

### Waiting for the user

- #11/#12 (una decisione, un cluster) — ripulire gli `__pycache__` della
  classe artefatti build: dashboards + math-pdf-to-md (tree Linux) E docx +
  xlsx (tree Mac, trovati in questa run dal validatore:
  `scripts/office/validators/__pycache__/__init__.cpython-314.pyc` e
  `scripts/office/__pycache__`)? RACCOMANDATO SÌ — cache rigenerabile,
  nessun contenuto toccato, il validatore ripasserebbe (classe: 4 istanze).
  Chiesto [2026-12-11 interattiva (non selezionata in approvazione selettiva),
  2026-12-11 schedulata come binaria, 2026-12-14 schedulata → fase 3: parked].
- diagrams (staging 2026-12-11, nessuna osservazione — gate failure Step 2) —
  stato (c) alla SECONDA review un-installed: live fermo (zero commit su
  `skills/diagrams` dal 12-11), bundle = directory byte-identici (verificato).
  INSTALLA `2026-12-11/diagrams.skill` su `~/.agents/skills/diagrams`
  (RACCOMANDATO — fix reale di gate, verificato alla staging; istruzioni in
  PENDING.md) o SCARTA la round: il gate failure riemerge alla prossima
  review.

### Arrived during this run

none — re-scan finale: lista = lista Step 1 (3 file), delta 0 in entrambe le
direzioni; controllo positivo su `comm` eseguito (file finto rilevato).

### Applied by default — object and it reverts

- Fix del draft schedulato (`scheduled-task-draft.md`, review-owned): path
  hardcodato Linux → machine-neutral (`$HOME/.agents`, root pinnato per
  macchina nel blocco attivazione). Reversibile via git; meccanico; nessun
  effetto esterno; nessun costo utente; la prossima firing Mac non dipende più
  dall'adattamento dell'agente al path sbagliato.
- defaults della review precedente: 1 presentato (diagrams staged), esito
  incerto — install pendente (seconda review un-installed), non ancora
  accettato né rifiutato: nessun dato per muovere il tier.

### Unconfirmed

none.

### Log integrity

- Pairing dal 2026-12-11: **6 gruppi UNPAIRED** (label headless Linux:
  `[.agents]` 12-11; `[Defaul_Opencode_Project]` 12-11/12-13 e 12-14 08:03;
  `[Obsidian]` 12-13) — sessioni headless che scrivono la scan line senza la
  riga 4-5. Non recuperabili retroattivamente; pattern ricorrente: le run
  headless completano gli item 1-3 e non i 4-5.
- Validatore live set (20 skill non-lock, tree Mac): 17 OK; FAIL: diagrams
  (staging non installato — decisione sopra), **docx e xlsx** (artefatti
  `__pycache__` cpython-314, stessa classe di #11/#12). Nessuna entry nuova:
  la classe è già in coda (cluster parked) e il vincolo "solo
  status/parked_until/resolved/resolution" impone il trasporto delle nuove
  istanze via record + `parked_until`, non via corpi.
- Conteggio skills: 46/46 con SKILL.md. Discrepanza storica nei due record del
  12-11 (44/44 nel REVIEW.md schedulato, 47/47 nel decision-list interattivo;
  il tree al commit f270e3a ne aveva 45): conti non riconciliati, nessun
  difetto attuale.
- Draft schedulato: DIFETTO TROVATO E CORRETTO — hardcodava
  `/home/frankel/.agents` in 4 punti; su Mac il probe del path Linux sarebbe
  terminato "review skipped — workspace offline" senza l'adattamento al root
  pinnato. Fix machine-neutral applicato; restates: ancora none; wrapper
  invariato ($HOME/.agents già corretto).
- Timer su ENTRAMBE le macchine, stessa finestra Mon 09:00, stessa log
  condivisa via git-sync (lag ~minuti): rischio run parallele. Verificato in
  questa run: nessuna scrittura Linux dopo le 08:03 (fetch 09:13 e 09:18) →
  claim loop non conteso; marker started scritto 09:18. RACCOMANDATA
  serializzazione (es. Mac 09:00, Linux 09:30) — decisione utente sui timer.
- Inbox/run-output: nessuno configurato (blocco attivazione: output `none`).
  Canale feedback MEMORY.md: letto; 0 item skill-correlati non rappresentati
  (le voci 2026-12-12 sync-doctor RED Mac-ssh/WoL sono infra, portate dalla
  memoria stessa, non osservazioni skill).
- Activation regression: entrambi i tier presenti (blocco AGENTS.md user-scope
  nel context + plugin attivo, context key iniettata). Scope user coperto.
- Header conformance: 0 hits su 3 file. Duplicate-id: 0 (re-run post-apply
  incluso); floor 13 = top 0013; contiguità 1–13. Riservatezza: 3 corpi letti
  integralmente; nessun segreto, nessuna specifica cliente.
- Deviazione di questa sessione, segnalata: `skill-load.sh` nel batch 2, non
  nel batch del probe (batch 1 = ls + invocazione skill); inoltre la
  rilettura pre-claim del marker è partita con path relativo dal cwd
  sbagliato (file esistente, riletto assoluto subito dopo: nessun dubbio sul
  contenuto). Ordine Step 5/6: status scritti prima del re-scan finale — il
  confronto è sui nomi di file, non sugli status: delta valido.
- Nota ambiente: ssh Mac→Linux non configurato (nessun `~/.ssh/config`, host
  key frankengard mai accettata — nessuna accettazione TOFU silenziosa da
  parte di una run unattended) → la verifica della tree Linux (pycache)
  resta preclusa dalle run Mac finché l'utente non stabilisce la direzione
  inversa (una volta, interattiva).

### Removed or proposed for removal

none — nessuna regola rimossa o proposta per rimozione; il fix del draft
riscrive path, non contenuto di regole.

### Skipped (needs manual review)

none — ogni entry aveva un disposition: 13 actioned, 11/12 parked con ask.

0 bundles staged, 0 bundles presented

keep-two (as of 09:26): 0 copies pruned, 1 kept as uninstalled (diagrams
2026-12-11 — seconda review un-installed, decisione sopra), 0 pending a grant
