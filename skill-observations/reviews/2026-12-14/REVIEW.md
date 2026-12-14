# Weekly Skill Review Complete — 2026-12-14

Due run schedulate indipendenti sulla stessa log condivisa via git-sync, stesso giorno e stessa finestra (conflitto rebase git-sync 09:12:09 CET, incidente sync-doctor 2026-12-14): record di entrambe le run, in ordine di firing.

## Run Mac — macbook-frankel, LaunchAgent com.user.weekly-skill-review, fired ~09:00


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

## Run Linux — frankengard, weekly-skill-review.timer, fired 09:11:07 CET


Run schedulata (`weekly-skill-review.timer`, fired 09:11:07 CET, modalità
scheduled-autonomous). Sessione `Defaul_Opencode_Project`, modello glm-5.3.
Coda all'ingresso: 3 open (0011, 0012, 0013 — 0013 mai reviewata in
precedenza); 0 parked; staged in attesa: `diagrams` (2026-12-11). Marker
d'ingresso: `completed 2026-12-11`.

Updated skills (0 osservazioni applicate a copie skill; 0 principi applicati
— tutti e 13 già attivi, nessuno nuovo o modificato):

**nessuna skill staged in questa run** — l'unico staging è una patch a un
file di stato (sync-doctor, osservazione 0013), non un bundle skill.

**memoria globale L1/L2** — nessuna nuova scrittura di questa run: il punto
(1) di 0013 era già applicato (trappola Mac PATH, `mem:4f040961aa7f639e`).

Workspace files scritti direttamente (owner: la review): `activation-tiers.txt`
(tiers ricontrollati, verdetto prompt, correzione stamp), `skill-updates/
PENDING.md` (voce patch sync-doctor), `skill-updates/2026-12-14/_target-files/
sync-doctor.{patch,expected}` (state-file patch — owner il processo che la
legge a runtime: sync-doctor orario), `session-starts.log` (riga 4-5 +
correzione activation), `review-step1-list.txt` / `review-step6-list.txt`,
stati di 0011/0012/0014 (parked) e 0013 (actioned) via `set-fields.sh`,
nuova entry 0014.

## Observations Actioned

- #13 — probe ssh del Mac senza export PATH — punto (1): regola già in
  memoria L1 (`mem:4f040961aa7f639e`, applicata prima di questa review);
  punto (2) verificato oggi: probe sync-doctor (righe 144-145 di
  `~/.agents/tools/sync-doctor`) NON esporta PATH, ma i comandi attuali del
  probe (solo `git`) risolvono già nel PATH di default via ssh (run
  registrate in 0013) → nessun fals RED noto oggi; patch difensiva staged:
  `2026-12-14/_target-files/sync-doctor.patch` (export
  PATH=/opt/homebrew/bin:/opt/homebrew/sbin in testa al comando remoto) —
  il falsativo diventa impossibile per estensioni future del probe.

corrected on apply: none.

## Yield

Ultima review: 2026-12-11. Da allora 2 entry scritte (0013 il 12-13 dalla
sessione di verifica sync Obsidian; 0014 oggi da questa run). Questa run:
+1 actioned (0013), +3 parked (0011, 0012, 0014 — fase 3 della regola
escalation: domanda binaria chiesta due volte senza risposta), 0 declined,
0 superseded. Unconfirmed: 0 (entry datate 12-11/12-13/12-14, soglia 30
giorni lontana).

## Family coherence

- Coda mono-skill; `siblings_checked` non vuoto su ogni entry; nessuna
  esclusione "assumed"; classe `__pycache__` = cluster di 3 entry
  (0011/0012/0014) con UNA sola decisione, parked insieme; 0 osservazioni
  loggate senza sibling check.
- Drift audit: non dovuto — audit del 12-11 con 0 derive, nessun nuovo
  membro nelle 4 famiglie dichiarate da allora (archify-pr, update
  2026-12-12, non appartiene a nessuna famiglia dichiarata; il set
  openspec* resta famiglia potenziale non dichiarata, nessuna osservazione
  la targetizza).

## Published skills

none — nessuna skill pubblicata in repo pubblica; starter principles
deferred #1/#2/#4 restano deferiti (condizione "prima skill pubblicata in
una repo pubblica" non verificata). Repeated-error rate: nessun confronto di
versioni in questa run.

## Parked

- #11 — dashboards `__pycache__` — unparks when: the user answers: ripulire
  i `__pycache__` da dashboards, math-pdf-to-md e presentation-skill?
  raccomandato sì (cache rigenerabile, nessun contenuto toccato).
- #12 — math-pdf-to-md `__pycache__` — stessa condizione, stesso cluster.
- #14 — presentation-skill `__pycache__` (5 pyc, terza istanza della
  classe, trovata dal sweep validatore di questa run) — stessa condizione,
  stesso cluster.

## Waiting for the user

- #11/#12 — la domanda binaria della classe (chiesta 2026-12-11 ×2:
  interattiva non selezionata + schedulata come binaria con raccomandato
  sì) — oggi fase 3 della regola: confluita nel parked condition, nessuna
  terza ask (silence never decides; alla risposta si unpark-a).
- Offerte (non entry): report upstream per le gate failure sulle skill
  npx-managed (b) — diagram-design (5 citazioni non qualificate), floorplan
  + 6 understand* (`argument-hint` top-level), vedi Log integrity. Nessun
  draft finché l'utente accetta; guard #3 di ricorrenza da valutare prima
  (1 run osservata per classe).

## Arrived during this run

- #14 — presentation-skill build artefact — scritta da questa run (terza
  istanza della classe 0011/0012, emersa dal sweep validatore su tutta la
  live set) — folded: parked con il cluster.

## Applied by default — object and it reverts

- 0013 punto (2) — patch difensiva al probe sync-doctor, staged
  (reversibile: non applicare la patch e resta tutto com'era). Criteri
  tutti soddisfatti: strutturale, nessun effetto esterno, nessun costo
  utente, non nuova skill, nessun VALUE, nessun conflitto. Punto (1) già
  applicato da sessioni precedenti (memoria L1).
- defaults della review precedente: 1 presentato (diagrams staging
  2026-12-11), 0 installati finora — accettazione non verificabile
  (l'install è atto manuale dell'utente, in attesa).

## Unconfirmed

none.

## Log integrity

- Pairing: 6 gruppi UNPAIRED dal 2026-12-11 — [12-11 .agents] 1 scan/0
  righe 4-5 (headless sync-doctor, già notato nella review 12-11);
  [12-11 Defaul_Opencode_Project] 11/3 (4 re-run piegate); [12-12
  Defaul_Opencode_Project] 9/5; [12-13 Defaul_Opencode_Project] 3/2;
  [12-13 Obsidian] 1/0; [12-14 Defaul_Opencode_Project] 2/1 — la sessione
  08:02-08:03 di stamattina NON è la firing del timer (journal: fired
  09:11:07): scan senza riga 4-5, nessuna outcome, run fantasma non
  recuperabile retroattivamente. Gruppi paired: [12-11
  Default_Opencode_Project] 1/1 (sessione Mac), [12-12 Obsidian] 1/1.
- Validatore live set: sweep su TUTTE le 46 skill (superset: Step 2 esige
  le sole category-a; 46 dir − 26 npx-locked = 20 di casa). Category-a: le
  3 fail note confermate — dashboards (#11), math-pdf-to-md (#12),
  diagrams (fix già staged, in attesa di install) — nessuna NUOVA fail
  (a). Category-b npx-managed (non stageable localmente, route upstream):
  diagram-design (5 citazioni `scripts/*.py` non qualificate per skill),
  floorplan + understand/understand-chat/understand-dashboard/
  understand-domain/understand-explain/understand-knowledge (frontmatter
  `argument-hint` top-level, 7 skill), presentation-skill (5 pyc → #14).
  Sweep eseguito con `python3 -B`: nessun bytecode lasciato dallo sweep
  stesso.
- Staged-work reconciliation: `diagrams` 2026-12-11 — bundle ==
  directory (2 membri byte-identici); bundle vs live DIFFERS (SKILL.md
  body da riga 15, la citazione §0 qualificata) → stato (c) NOT installed:
  live fermo a 2026-12-08 06:19, pre-staging. PRIMA review che lo trova
  un-installed → surface come awaiting install; l'escalation
  install-or-discard scatta alla SECONDA review un-installed. Manifest
  entry resta; `.seed/` presente, re-hash DIFFERS = copia editata dopo il
  seed (round con fix, atteso); bundle==directory quindi nessuna
  discrepanza producer.
- Inbox/run-output: nessuno configurato (activation block: output `none`).
  Canale feedback MEMORY.md: letto (L1 in contesto), 0 item non
  rappresentati nel log.
- Activation regression: entrambi i tier presenti (blocco user-scope via
  chezmoi `private_AGENTS.md.tmpl` + plugin `task-observer-activation.ts`,
  context key iniettata a ogni prompt di questa sessione); scope user
  coperto. Stamp del blocco (v3.13.0) UGUALE allo stamp del template
  corrente (environments.md riga 159): NESSUN lag — la riga 4-5 iniziale
  delle 09:12 confrontava col metadata.version (v3.14.0), confronto
  vietato dalla regola: corretta in session-starts.log e
  activation-tiers.txt. Scheduled prompt: restates none (rilettura 19
  righe di scheduled-task-draft.md, prima riga identica a quella ricevuta);
  nessuna riga chiede di creare/cambiare/cancellare task.
- Header conformance: 0 hits (Step 1 su 3 file; Step 6 su 4). Duplicate-id:
  0 (Step 1 e Step 6); floor 13 → 14 alla creazione di 0014; contiguità
  1–14. Nota: 0013 era stata loggata senza le chiavi `resolved:` /
  `resolution:` (opzionali): il primo set-fields plan le ha richieste →
  aggiunte vuote via editing tool prima dell'applicazione del piano.
- Skills root: 46/46 directory con SKILL.md (nessuna non caricabile).
- Riservatezza: 4 corpi open letti integralmente in questa run — nessun
  segreto, nessuna specifica cliente; frontmatter di tutte via scan.

## Removed or proposed for removal

none — nessuna regola dimostratesi non esercitata; la classe `__pycache__`
propone la rimozione di artefatti generati (non regole): è la decisione
parked dell'utente, non un removal della review.

## Skipped (needs manual review)

none — ogni entry ha un disposition: 0013 actioned; 0011/0012/0014 parked
sulla domanda binaria clusterizzata.

0 bundles staged, 0 bundles presented (diagrams.skill della run 2026-12-11
ri-presentato per nome: install pendente, classificazione (c) qui sopra)
keep-two (as of 09:34): 0 copies pruned, 1 kept as uninstalled (diagrams,
prima round), 0 pending a grant
