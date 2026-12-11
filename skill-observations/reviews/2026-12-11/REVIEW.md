## Weekly Skill Review Complete — 2026-12-11

Run schedulata (`weekly-skill-review.timer`, fired 23:02:19 CET, modalità
scheduled-autonomous). Sessione `Defaul_Opencode_Project`, modello glm-5.3.
Il record interattivo di stasera (`decision-list.md`) ha completato l'apply
approvato in forma selettiva (2 righe L1 + 2 fatti L2 + npm install Mac +
registrazione timer su entrambe le macchine + #11 loggata, checkpoint 23:04)
ma si è chiuso prima del bookkeeping: status mai scritti (#1/#5/#6 ancora
open al mio scan delle 23:03), nessun REVIEW.md, timestamp mai. Questa run
ha riverificato ogni punto su fonti fresche e completato il bookkeeping; la
riconciliazione sul Mac è in Log integrity.

Updated skills (3 osservazioni actioned, 0 principi applicati — tutti e 13
già attivi, nessuno nuovo o modificato):

**diagrams** — citazione §0 `references/type-<nome>.md` qualificata come
`diagram-design/references/type-<nome>.md` (gate 1 del validatore; i file
`type-*.md` vivono nell'albero npx-managed di diagram-design, verificati 8+);
nessuna osservazione: gate failure emerso dal pass validatore live-set di
Step 2. Staged: `skill-updates/2026-12-11/diagrams{,.skill}`.

**memoria globale L2** (file scritto direttamente, owner agente-memoria) —
nuovo fatto `mem:0b1ee5c4d20b2e02`: workaround favicon/Parcel per
web-artifacts-builder da eseguire prima del primo `bundle-artifact.sh`.

Workspace files scritti direttamente (owner: la review): `activation-tiers.txt`
(tiers ricontrollati + verdetto scheduled prompt: restates none),
`scheduler-registered.txt` (creato — timer verificato via `systemctl
--user list-timers`), `skill-updates/PENDING.md` (creato, manifest iniziale),
`review-step1-list.txt` / `review-step6-list.txt`, `0011` riga `escalated:`
(seconda ask binaria), `session-starts.log` (riga 4-5 della sessione).

### Observations Actioned
- #1 — DECIDED OpenCode port: activation tiers — upstream declinato
  dall'utente (decisione registrata nell'entry); trasporto locale già
  presente e verificato: L2 `mem:5699383f42d5cb5e` + riga L1 + plugin
  `task-observer-activation.ts` attivo (context key iniettata in questa
  sessione). Chiusa come già-applicata.
- #5 — web-artifacts-builder favicon/bundler — workaround trasportato in
  memoria L2 `mem:0b1ee5c4d20b2e02`; upstream differito alla soglia di
  ricorrenza (guard #3: 1 sessione finora).
- #6 — presentation-skill npm deps — regola già in L1+L2
  (`mem:31854de940e901dc`); dipendenze Node verificate presenti su Linux E
  Mac (probe ssh: `node_modules/pptxgenjs` e `jszip`; installate dalla
  sessione interattiva stessa prima della chiusura); upstream sotto soglia
  (1 sessione osservata).

corrected on apply: none.

### Yield
Ultima review registrata: mai. Totale 12 entry scritte (tutte oggi); 7
actioned in-session prima di questa run; questa run: +3 actioned (1, 5, 6),
+1 scritta (12), 0 declined, 0 superseded, 0 parked, 2 open con ask pendente
(11, 12). Unconfirmed: 0 (tutte datate 2026-12-11, soglia 30 giorni lontana).

### Family coherence
- Coda tutta mono-skill; `siblings_checked` non vuoto su ogni entry; nessuna
  esclusione "assumed"; nessuna osservazione multi-skill parzialmente
  applicata; 0 osservazioni loggate senza sibling check.
- Drift audit: non dovuto — l'audit interattivo di oggi ha dato 0 derive e
  nessun nuovo membro è entrato nelle 4 famiglie registrate (cadence
  mensile). Nota: il set `openspec*` (7 skill + satellite) è una potenziale
  famiglia non dichiarata; nessuna osservazione la targetizza, la
  dichiarazione resta rinviata al primo bisogno (pattern delle 4 esistenti).

### Published skills
none — nessuna skill pubblicata in repo pubblica. Principi starter deferiti
#1/#2/#4 (licenza, attribuzione, riservatezza — `starter-principles-deferred.md`)
restano deferiti: condizione "prima skill pubblicata in una repo pubblica" non
verificata. Repeated-error rate: nessun confronto di versioni in questa run.

### Parked
none.

### Waiting for the user
- #11 — dashboards `__pycache__` — ripulire i `__pycache__` da dashboards E
  math-pdf-to-md (osservazione 12)? RACCOMANDATO SÌ: cache rigenerabile,
  nessun contenuto toccato, il validatore ripasserebbe. Chiesto
  [2026-12-11 interattiva (non selezionata), 2026-12-11 schedulata come
  binaria]. Alla prossima review senza risposta va `parked` (fase 3 della
  regola escalation).
- #12 — math-pdf-to-md `__pycache__` — stessa domanda, stesso cluster (prima
  ask: questa run).

### Arrived during this run
- #12 — math-pdf-to-md build artefact — scritta da questa run (stessa classe
  di #11, emersa dal sweep validatore su 19 skill); lasciata OPEN con l'ask
  binaria clusterizzata.

### Applied by default — object and it reverts
- diagrams — fix citazione qualificata, staged (reversibile: non installare
  il bundle e resta tutto com'era). Criteri tutti soddisfatti: meccanico,
  nessun effetto esterno, nessun costo utente, non nuova skill, nessun VALUE,
  nessun conflitto.
- defaults della review precedente accettati: n/d — la interattiva di stasera
  non ha raggiunto outcome (nessun default mai presentato).

### Unconfirmed
none.

### Log integrity
- Pairing: 2 gruppi UNPAIRED — `[.agents]` (1 scan, 0 righe 4-5: sessione
  headless sync-doctor) e `[Defaul_Opencode_Project]` (9 scan, 3 righe 4-5:
  turni pre-checkpoint odierni, 4 re-run piegate). Non recuperabili
  retroattivamente, segnalati.
- Validatore live set COMPLETO: 19 skill di casa (la run interattiva ne aveva
  validate 4) → 16 OK; dashboards FAIL (artefatto, #11), math-pdf-to-md FAIL
  (artefatto, #12 nuova), diagrams FAIL (citazione, staged e risolta).
  L'under-scoping del pass precedente nascondeva due difetti reali.
- Riconciliazione col record interattivo (Mac, #6): il claim "node_modules
  assente sul Mac" (D1, 22:56) era vero quando scritto; la stessa sessione
  interattiva ha eseguito l'install prima di chiudere (checkpoint 23:04,
  "npm install Mac 29 packages verificato"), morendo però prima delle
  scritture di status. Il probe ssh indipendente di questa run conferma
  `pptxgenjs` e `jszip` presenti; la "ricorrenza confermata su 2 ambienti"
  decade a 1 sessione osservata con frizione (guard #3). Principi attivi
  applicati: #9 (baseline misurata prima di attribuire) e #10 (fetch the
  instance).
- Inbox/run-output: nessuno configurato (blocco attivazione: output `none`).
  Canale feedback MEMORY.md: letto, 0 item non rappresentati nel log.
- Wrapper servizio: parent bash TERM'inato a 23:03:15 (journal:
  `code=killed, status=15/TERM`) mentre la sessione proseguiva lato server —
  il completamento è gated dal timestamp Step 8 (scritto), non dallo stato
  del servizio.
- Activation regression: entrambi i tier presenti; scope user coperto;
  scheduled prompt letto (22 righe): restates none, nessuna creazione/
  modifica/cancellazione di task richiesta.
- Header conformance: 0 hits su 12 file (hits 0, difetti 0, normalizzati 0).
  Duplicate-id: 0; floor 12 = top 0012; contiguità 1–12.
- Skills root: 44/44 directory con SKILL.md (nessuna non caricabile).
- Riservatezza: 4 corpi open letti integralmente in questa run — nessun
  segreto, nessuna specifica cliente; frontmatter di tutte le 12 via scan.

### Removed or proposed for removal
none — prima review con outcome; nessun contenuto dimostratosi non
esercitato (principio #5 pruning attivo, nessuna storia di utilizzo ancora).

### Skipped (needs manual review)
none — ogni entry OPEN ha un disposition: 1/5/6 actioned, 11/12 ask binaria.

1 bundle staged, 1 bundle presented (diagrams.skill — percorso e istruzioni
in `skill-updates/PENDING.md`; nessun canale card in OpenCode, la presentazione
è il percorso in chat + manifest)
keep-two (as of 23:15): 0 pruned, 1 kept as uninstalled (prima round, mai
installato), 0 pending a grant
