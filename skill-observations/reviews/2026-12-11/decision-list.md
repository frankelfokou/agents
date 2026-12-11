# Review record — 2026-12-11 (prima review, fallback interattiva)

Workspace: `/home/frankel/.agents` (scope: user). Coda OPEN: 0001, 0005, 0006.
Tutti e tre i target sono skill **(b) npx-managed** (lock: 26 voci): l'apply va su
memoria/regole locali e su fix operativi, **mai sui payload** (un `npx skills update`
li riscrive). Nessuna skill di casa in coda → nessuno staging di copie.

## Integrità (Step 1-2)

- duplicati-id 0, gap-id 0, floor ok, contiguità 1-10 ok
- header-conformance: **0/10** (prima run su log vivo: hits 0 → difetti 0, normalizzati 0)
- sweep archiviazione: nulla da muovere (7 actioned tutti `resolved: 2026-12-11` → domani)
- pairing: **2 gruppi UNPAIRED** — `[Defaul_Opencode_Project]` (turni pre-checkpoint di
  oggi: 8 scan vs 2 righe 4-5) e `[.agents]` (sessione headless sync-doctor: 1 scan, 0
  righe 4-5). Non recuperabili retroattivamente: segnalati, non riscritti.
- starter marker: file=`6`, set=`Starter set version: 6` → riconciliazione **non dovuta**.
  Nota: lo scan di inizio sessione diceva "marker absent" mentre il file esiste con `6`
  (discrepanza di formato da tenere d'occhio, non bloccante).
- principi attivi: 4/4 (starter #3, #5, #7, #10). Registry famiglie creato oggi →
  drift audit: **0 derive** (le regole condivise vivono nelle righe L1 citate dal
  registry, tutte presenti: mem:14c248…, mem:8c46f…, mem:70dabb…, regole contrasto visuals).
- inbox/run-output: nessuno configurato (blocco attivazione: "write their output to:
  none"). Canale feedback MEMORY.md: letto, **0 item** non rappresentati nel log.
- activation-tiers.txt: scritto (scope user coperto: blocco in `~/.config/opencode/AGENTS.md`
  + plugin `task-observer-activation.ts`; riga pre-skill nomina il batch completo).
- validatore sulle skill di casa (a): visuals OK, ui OK, skill-doctor OK,
  **dashboards FAIL** (artefatto build: `tiers/t3-streamlit/__pycache__/wb.cpython-315.pyc`).
- skills root: 47/47 con SKILL.md (nessuna directory non caricabile).

## Coda per decisione (bucket)

### D1 — regole locali per difetti di payload npx (0005 + 0006)

**0006 presentation-skill** (v0.14.0 da package.json; currency unverified — può essere
già fixed upstream; non dichiara sorgente):
- presence check: regola L2 **presente** (`31854de940e901dc`), riga L1 **assente**;
  `node_modules` **assente sul Mac** → ricorrenza confermata su 2 ambienti (Linux:
  build rc 2 su deck-qa; Mac: il primo build del renderer fallirà).
- apply proposto: promuovere la riga L1 + `npm install --no-audit --no-fund` nella
  cartella della skill sul Mac **ora**. Verifica: `node_modules` presente sul Mac.
- upstream: soglia ricorrenza (guard #3) raggiunta → bozza issue opzionale. La skill
  non dichiara repo: serve che tu indichi la provenienza; bozza letta e inviata da te.

**0005 web-artifacts-builder** (versione sconosciuta; currency unverified):
- presence check: **nessun** fatto memoria col workaround (solo il corpo dell'entry).
- apply proposto: fatto L2 col workaround operativo — prima del primo
  `bundle-artifact.sh`: `sed -i '/favicon.svg/d' index.html` oppure
  `cp public/favicon.svg .` (Parcel non risolve `/favicon.svg` alla root).
- upstream: **differita** (1 sola sessione, guard #3: si ripropone alla prossima review
  se ricapita — il conteggio ricorrenza parte oggi).

### D2 — 0001: trasporto della mappa dei tier di attivazione OpenCode

- upstream già declinato dall'utente (registrato nell'entry, 2026-12-11).
- Implementazione locale **già attiva e funzionante**: blocco in AGENTS.md + plugin
  auto-caricato (`session.hook("prompt")` + `instructions.entry.put`, nessuna
  registrazione in opencode.json) — il context key iniettato a ogni prompt lo dimostra.
- Manca solo il trasporto durevole della conoscenza (mapping + principio
  "l'adattamento vive fuori dal payload dell'installer").
- Opzioni: (a) memoria L2 + riga L1 breve — Recommended; (b) chiudere senza scrivere;
  (c) companion `task-observer-extras` (sproporzionato per sola documentazione).

### D4 — dashboards: gate validatore

- FAIL solo per artefatto build (`__pycache__`, cache Python rigenerabile, nessun
  contenuto toccato). Apply: `rm -rf` della sola `__pycache__`, poi validatore → atteso OK.

### D3 — Step 0: review schedulata (nessuna registrata, decline file assente)

- Regime: scheduler locale (systemd user / launchctl) raggiunge il workspace →
  registrazione legittima e verificabile.
- Proposta: timer `weekly-skill-review` (OnCalendar lunedì 09:00, Persistent, offline
  policy nel prompt) su Linux + LaunchAgent equivalente su Mac; modalità
  scheduled-autonomous (apply solo su copie staged, mai live). Marker
  `scheduler-registered.txt` scritto solo dopo verifica che lo scheduler lista il task.

## Vincoli rispettati (Step 3)

- siblings_checked: non vuoto su tutte e 3; nessuna esclusione "assumed".
- commands_verified: compilato su tutte e 3 (0001: NOT RUN esplicito per il service
  restart, che avrebbe chiuso la sessione scrivente).
- Riservatezza: nessun segreto né specifica cliente nei corpi; nessun esempio quotabile.
- use_evidence: nessuna (tutte date 2026-12-11 → niente "unconfirmed").
- Id reconciliation: bucket {D1: 0005+0006, D2: 0001} = coda Step 1, entry per entry.

## Esiti (approvazione selettiva, 23:05)

- D1 locale APPLICATO: riga L1 npm-install promossa (mem:31854de940e901dc); favicon in L2 (88ad9c5b670ec9f9); node_modules installato e verificato sul Mac (29 packages, require.resolve pptxgenjs OK). 0005 e 0006 → actioned.
- D1 upstream: NON selezionato — e istruzione esplicita dell'utente dopo l'approvazione: nessuna operazione che contatti l'upstream. Nessun fetch di versioni mai eseguito (currency dichiarata unverified nelle entry); la review schedulata è local-only per costruzione (nessuna riga opt-in nel file istruzioni).
- D2 APPLICATO: L2 5699383f42d5cb5e + riga L1 in Convenzioni. 0001 → actioned.
- D4 NON approvato: finding loggato come 0011 (open, escalated: riproposta come binaria alla prossima review).
- D3 REGISTRATO: timer systemd (NEXT Mon 2026-12-14 09:04:58 CET) + LaunchAgent Mac. Nota operativa: OnBootSec=30min all'enablement era già trascorso → il servizio è partito subito (23:02) ed è stato fermato al primo step (nessun marker, nessuna scrittura alle entry; solo la sua riga session-start); OnBootSec rimosso dal timer (il catch-up lo garantisce Persistent=true). Draft prompt in scheduled-task-draft.md (non ristata la procedura); wrapper ~/.agents/tools/weekly-skill-review (modello pro del giorno da planner.md, guard 45 min).
- Completion check in sospeso: la prima run (Mon 2026-12-14) deve raggiungere il workspace e lasciarvi una scrittura dal contesto del task stesso.
- Step 8: last-review-date.txt = 2026-12-11. Re-scan finale: files 11, open=1 (0011), actioned=10.
