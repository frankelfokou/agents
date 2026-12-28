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
- **Stato 2026-12-28 (installato su Linux):** patch applicata a
  `~/.local/state/sync-doctor/ESCALATION.md`, sha256 finale verificato
  `61ed1998bbc88a98c5a489d9babf3c851cc550dd9a0604e48634a0090ce3b691`
  (10261 byte). Comando originario (non più da eseguire):
  `patch -u ~/.local/state/sync-doctor/ESCALATION.md -i ~/.agents/skill-updates/2026-12-28/_target-files/ESCALATION.md.patch`
  (oppure copia `_target-files/ESCALATION.md.changed` dopo aver verificato
  l'hash live sopra) e verifica sha256 finale
  `61ed1998bbc88a98c5a489d9babf3c851cc550dd9a0604e48634a0090ce3b691`.
  Il file vive in una state dir non-git: nessuna pausa Syncthing.
- **Install:** applica `2026-12-14/_target-files/sync-doctor.patch` con
  `patch -u ~/.agents/tools/sync-doctor -i ~/.agents/skill-updates/2026-12-14/_target-files/sync-doctor.patch`
  (o copia `_target-files/sync-doctor.expected` dopo aver verificato l'hash
  live sopra) e verifica: sha256 del file patched =
  fe1ef869eadc837b8342c5a181bf60bffab31dd0662083f86024f69cceb72516. Il file
  vive nel repo git-synced `~/.agents`, non in chezmoi: nessuna pausa
  Syncthing necessaria, l'auto-commit git-sync rende visibile l'applicazione.
  La prossima sessione interattiva con l'utente presente puo applicarla come
  atto della review se l'hash live combacia ancora.

## Round 2026-12-21 — 14 osservazioni staged, nessun install

- **Producer:** review interattiva 2026-12-21 (approvazione «Approva tutte»),
  record `skill-observations/reviews/2026-12-21/REVIEW.md`.
- **Contenuto:** 3 bundle skill (`datadog`, `superproductivity`, `dashboards`),
  5 patch `_target-files/` (AGENTS.md, builder.md, planner.md, sync-doctor,
  opencode-model-autoswitch). Dettagli e comandi di verifica in
  `2026-12-21/ROUND.md`.
- **Stato osservazioni:** 0014–0028 actioned con `resolution` che punta al
  percorso staged; 0029 già actioned da un'altra sessione, non ri-applicata.
  Nessun file live modificato da questa review.
- **sync-doctor 2026-12-14 — SUPERSEDATO:** la patch PATH del 12-14 non va più
  installata (live mutato a sha256 `086197d5`). Il fix è ri-staged dentro
  `2026-12-21/_target-files/sync-doctor.patch` su base live attuale.
- **0024:** staged opzione (b) raccomandata, ma la scelta umana a/b/c resta aperta.
- **diagrams 2026-12-11:** invariata, ancora (c), decisione installa/scarta aperta.

## Decisioni pendenti (review 2026-12-14, Mac)

- **diagrams 2026-12-11** — stato (c) alla SECONDA review un-installed: live fermo
  (zero commit su `skills/diagrams` dal 12-11), bundle = directory (byte-identici,
  verificato in questa run). Decisione binaria: INSTALLA
  `2026-12-11/diagrams.skill` su `~/.agents/skills/diagrams` (istruzioni nella voce
  del 12-11; RACCOMANDATO — fix reale di gate, verificato alla staging) OPPURE
  scarta la round: il gate failure riemerge alla prossima review.
- **Classe **pycache** (nessuna entry nuova — cluster 0011+0012, parked)** — il
  validatore su tree Mac trova in questa run 2 nuove istanze: docx
  (`scripts/office/validators/__pycache__/__init__.cpython-314.pyc`) e xlsx
  (`scripts/office/__pycache__`). Con dashboards e math-pdf-to-md (tree Linux,
  cpython-315, non verificabili da Mac: artefatti gitignored + ssh Mac→Linux non
  configurato) la classe conta 4 skill. L'ask binaria parked copre ora tutta la
  classe; risposta sì = pulizia di tutte le istanze raggiungibili + validatore.

## Riconciliazione session-start step 6 — 2026-12-20 14:12 (sessione sync-doctor, run 14:04:27)

Nessun install eseguito in questa sessione; solo verifica anti-drift prima dell'annuncio. Entrambe le voci restano in attesa della review/decisione utente.

- **diagrams 2026-12-11** — classificazione (c) RICONFERMATA: live fermo (ultimo commit 12-08 `919d99c`, working tree pulito, mtime 12-08); staged vs live = 2 soli hunks: riga 25 (il fix dichiarato del path qualificato) + riga 2 (`name: "diagrams"` vs `name: diagrams`, quoting NON dichiarato nel per-change, YAML-equivalente). Live non porta nulla che lo staged non abbia. Decisione binaria invariata (INSTALLA raccomandato / scarta).
  - NOTA seed: `.seed/diagrams.sha256` (`d413bfc6`) NON combacia né col live (`4fd96eda`, fermo da prima della staging) né con lo staged finale (`2ed5bef4`): il seed di questa round non è un anchor affidabile; le prossime verifiche usino il diff di contenuto, non il seed.
- **sync-doctor 2026-12-14 (patch PATH, osservazione 0013)** — live MUTATO dopo la staging (evoluzione check v4, ~12-17): sha256 registrata `842d3e88` → attuale `086197d5`. Il patch si applica ancora (dry-run: Hunk #1 at 190, offset +48, rc=0) MA gli anchor hash della voce (base registrata e expected `fe1ef869`) sono stantii: NON installabile come registrato. Alla prossima review: re-staging del fix su base live attuale (caso (d) del gate: merge con live come base).

## Riconciliazione review schedulata — 2026-12-21 22:26 (scheduled-autonomous, record `reviews/2026-12-21-scheduled/REVIEW.md`)

Nessun install eseguito; 0 osservazioni OPEN (le 14 dell'interactive 12-21 restano `actioned`). Gate: tutte le 4 copie skill e le 6 patch restano stato (c) — live non porta alcun fix staged. Nessuna voce di manifest rimossa (nessuna (a)/(b)), nessuna directory staging senza voce.

- **diagrams 2026-12-11** — (c) confermata, TERZA review un-installed: live fermo (ultimo commit 12-08 `919d99c`), staged porta solo la riga 25 (path qualificato `diagram-design/references/...`) + quoting `name:`. Decisione binaria INSTALLA/scarta ormai oltre la seconda review — da chiudere.
- **dashboards / datadog / superproductivity 2026-12-21** — (c) confermate: fix 0027 / 0017 / 0021+0023 assenti da live.
- **sync-doctor 2026-12-21 patch** — live sha256 `086197d5e427e126` ancora pari alla base del patch: applicabile. La patch 12-14 resta SUPERSEDATA.
- **Classe `__pycache__` (0011/0012/0016)** — parked, condizione (risposta utente sì/no) unmet in run autonoma; classe allargata a docx/xlsx (tree Mac, run 12-14).

## Chiusura decisioni pendenti — 2026-12-27 (sessione sync-doctor, autorizzazione utente)

Tutte le decisioni aperte sono state chiuse e applicate:

| Decisione                                                                                                                                                                                                                                 | Esito                            | Verifica                                                                                                                                                                                                                                                                                                                               |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Classe `__pycache__` (0011/0012/0016 + docx/xlsx)                                                                                                                                                                                         | **SÌ + prevenzione strutturale** | rimossi 22 `.pyc` in 4 `__pycache__`; `run_onchange_after_no-pycache.sh.tmpl` scrive `no_pycache.pth` (`sys.dont_write_bytecode=True`) nella user-site; verificato `True` su Linux 3.15 e Mac 3.14; 3 osservazioni marcate `actioned`                                                                                                  |
| `diagrams` 2026-12-11                                                                                                                                                                                                                     | **INSTALLA**                     | unpack `diagrams.skill`, `diff-staged.sh` = IDENTICAL                                                                                                                                                                                                                                                                                  |
| Round interattivo 2026-12-21 (3 bundle + 5 patch)                                                                                                                                                                                         | **INSTALLA TUTTO**               | unpack `datadog.skill`, `superproductivity.skill`, `dashboards.skill` (tutti IDENTICAL); 4 patch applicati ai sorgenti chezmoi; `sync-doctor.patch` parzialmente superato: Hunk 2 (pausa) già sostituito da `paused.since`/`PAUSE_GRACE_MIN=30`, applicati Hunk 1 (PATH ssh Mac) e Hunk 3 (riga ricorrenza nel prompt) a mano sul live |
| Nota: il vecchio `sitecustomize.py` della prima versione del fix no-pycache è stato rimosso perché su macOS il `sitecustomize.py` di Homebrew ha precedenza sulla user-site; il `.pth` gira dopo `sitecustomize` su entrambe le macchine. |                                  |                                                                                                                                                                                                                                                                                                                                        |
| Nessun install eseguito in questa run; 2 osservazioni OPEN chiuse come già applicate da sessioni precedenti (0030, 0032); 2 nuovi bundle staged per gate failure del validatore.                                                          |                                  |                                                                                                                                                                                                                                                                                                                                        |

### Voci precedenti rimosse dalla coda (tutte stato (a) installed)

Confermato il 2026-12-27 su Linux e riconfermato oggi su Mac:

| Voce                                                                                                                                                                                                                                        | Esito gate 2026-12-28                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `2026-12-11/diagrams` (bundle)                                                                                                                                                                                                              | `diff-staged.sh` = IDENTICAL → (a) installed                                                                                                                                                                                                |
| `2026-12-11/diagrams.skill`                                                                                                                                                                                                                 | bundle = directory, installed                                                                                                                                                                                                               |
| `2026-12-21/datadog`, `2026-12-21/superproductivity` (bundle)                                                                                                                                                                               | IDENTICAL → (a) installed                                                                                                                                                                                                                   |
| `2026-12-21/dashboards` (bundle)                                                                                                                                                                                                            | `SKILL.md` frontmatter equal by value + body byte-equal; le 3 differenze residue sono dati runtime live (`tiers/t1-duckdb/data.json`, `tiers/t2-marimo/__marimo__/session/app.py.json`) e `.cache` staged-only → (a) per il contenuto skill |
| `2026-12-14/_target-files/sync-doctor.patch`                                                                                                                                                                                                | SUPERSEDATO dal 12-21, già applicato a mano il 12-27                                                                                                                                                                                        |
| `2026-12-21/_target-files/*` (5 patch)                                                                                                                                                                                                      | applicati ai sorgenti chezmoi il 12-27, confermati in `PENDING.md` §Chiusura decisioni pendenti                                                                                                                                             |
| Le directory staging/install ancora presenti su questo tree (`2026-12-11`, `2026-12-14`, `2026-12-21`) sono (a) e prunabili per keep-two: non rimosse in run autonoma senza delete grant (4 copie skill + 2 dirs di patch pending a grant). |                                                                                                                                                                                                                                             |

### Nuova staging — 2026-12-28 (2 bundle, gate failure del validatore)

- **Producer:** review schedulata 2026-12-28 (`Default_Opencode_Project`, scheduled-autonomous).
- **Ids applicati:** nessuna osservazione — Step 2, due gate failure del validatore sull'intera live set (29 skill category-(a) non lock-managed su 55 installate; dopo pulizia autorizzata dei `__pycache__` residui: 27/29 verdi, 2 FAIL).
- **Per-change:**
  - `hallmark` — `SKILL.md` frontmatter: rimossa top-level `argument-hint:`, aggiunta `metadata.argument-hint: "<prompt> | redesign <path> | audit <path>"`. Fix del gate 4 (chiave top-level fuori dall'Agent Skills set). Skill category-(b) (provenienza Nutlope/hallmark MIT + adattamento locale): il fix resta staged, non tocca l'upstream. Regression: 0 osservazioni passate citano questa sezione, 0 re-checked, 0 handled worse.
  - `shadcn` — `SKILL.md` frontmatter: rimossa top-level `user-invocable: false`, aggiunta `metadata.user-invocable: "false"`. Stessa classe di gate. Skill category-(b) (provenienza shadcn-ui/ui MIT + adattamento locale). Regression: 0 osservazioni passate, 0 handled worse.
- **Verifica:** `validate-skill-bundle.py <staged> --live skills/<name> --pack <name>.skill` → OK per entrambi (hallmark 186 membri, shadcn 22 membri; round trip byte-identico; core 168 / 310 righe, ceiling none).
- **Copy list:** unica radice skill su questa macchina `~/.agents/skills`; il tree è git-tracked e condiviso via git-sync con Linux (stessa provenienza, nessuna divergenza).
- **upstream:** not checked (no opt-in) — la correzione è locale al frontmatter adattato, non inviata upstream.
- **Stato 2026-12-28 (installato):** estratti `hallmark.skill` e `shadcn.skill` su `~/.agents/skills`; `diff-staged.sh` = IDENTICAL per entrambi e `validate-skill-bundle.py` = `OK: all gate checks passed`. Nessuna azione rimasta.
