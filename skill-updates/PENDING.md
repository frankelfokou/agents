# PENDING — staged updates in attesa di install

Stato iniziale alla creazione del manifest (2026-12-11, review schedulata):
sotto `skill-updates/` esisteva solo la staging di questa run
(`2026-12-11/diagrams`); nessun'altra directory skill non identica al live.

## diagrams — 2026-12-11

- **Producer:** review schedulata (`weekly-skill-review.timer`, session
  `Defaul_Opencode_Project`, scheduled-autonomous).
- **Ids applicati:** nessuna osservazione — gate failure emerso dal pass di
  Step 2 (validatore sull'intera live set di casa, 19 skill, non solo le 4
  della run interattiva precedente).
- **Per-change:** `SKILL.md` §0, riga "tipo che `diagrams` non ha": citazione
  `references/type-<nome>.md` → `diagram-design/references/type-<nome>.md`.
  Il path non qualificato falla il gate 1 del validatore (nessuna istanza in
  tree); i file `type-*.md` vivono nell'albero npx-managed di
  `diagram-design` (verificato: 8+ file presenti), che non si modifica ma si
  cita qualificato per skill.
- **Regression:** 3 osservazioni passate citano `diagrams` (0002, 0003, 0007
  — tutte come esclusioni sibling, nessuna tocca la tabella §0): 3 re-checked,
  0 handled worse.
- **Verifica:** `validate-skill-bundle.py --live --pack` → OK (23:10 CET);
  round trip 2 membri byte-identici; core 132 righe, ceiling non gating.
- **Copy list:** unica radice skill su questa macchina `~/.agents/skills`
  (nessuna copia in `~/.config/opencode` né nei progetti aperti); il Mac
  riceve lo stesso tree via git-sync — stessa provenienza, non divergenza.
- **seeded_from:** live (prima round per questa skill; hash in
  `2026-12-11/.seed/diagrams.sha256`).
- **depends_on_unverified:** none.
- **Install:** estrai `2026-12-11/diagrams.skill` su
  `~/.agents/skills/diagrams` (2 file: `SKILL.md`, `scripts/nodes.py`);
  il tree è git-tracked, l'install sarà visibile al prossimo auto-commit
  git-sync e la prossima review la classificherà (a) installed.

## sync-doctor (state-file patch, osservazione 0013) — 2026-12-14

- **Producer:** review schedulata 2026-12-14 (`weekly-skill-review.timer`,
  sessione `Defaul_Opencode_Project`, scheduled-autonomous); osservazione 0013.
- **Per-change:** probe Mac (righe 144-145) — aggiunto
  `export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:$PATH";` in testa al
  comando remoto ssh. Il probe oggi invoca solo `git` (risolve nel PATH di
  default via ssh: run registrate in 0013), quindi nessun fals RED noto; il
  fix rende impossibile il falsativo per estensioni future del probe
  (syncthing, gitleaks, mem-sync vivono in /opt/homebrew/bin, fuori dal PATH
  non interattivo via ssh).
- **Live path facts:** `~/.agents/tools/sync-doctor` — 12204 byte,
  sha256 842d3e88c965181cdb56610fc1add83fb60c05a63796de945830f03764d77503,
  regular file (non symlink), resolved /home/frankel/.agents/tools/sync-doctor.
- **Expected result:** 12262 byte, sha256
  fe1ef869eadc837b8342c5a181bf60bffab31dd0662083f86024f69cceb72516 (file
  intero in `_target-files/sync-doctor.expected`).
- **Regression:** 1 istanza passata cita sync-doctor (0013, questa): 1
  re-checked, 0 handled worse.
- **depends_on_unverified:** none.
- **Install:** applica `2026-12-14/_target-files/sync-doctor.patch` con
  `patch -u ~/.agents/tools/sync-doctor -i ~/.agents/skill-updates/2026-12-14/_target-files/sync-doctor.patch`
  (o copia `_target-files/sync-doctor.expected` dopo aver verificato l'hash
  live sopra) e verifica: sha256 del file patched =
  fe1ef869eadc837b8342c5a181bf60bffab31dd0662083f86024f69cceb72516. Il file
  vive nel repo git-synced `~/.agents`, non in chezmoi: nessuna pausa
  Syncthing necessaria, l'auto-commit git-sync rende visibile l'applicazione.
  La prossima sessione interattiva con l'utente presente puo applicarla come
  atto della review se l'hash live combacia ancora.
## Decisioni pendenti (review 2026-12-14, Mac)

- **diagrams 2026-12-11** — stato (c) alla SECONDA review un-installed: live fermo
  (zero commit su `skills/diagrams` dal 12-11), bundle = directory (byte-identici,
  verificato in questa run). Decisione binaria: INSTALLA
  `2026-12-11/diagrams.skill` su `~/.agents/skills/diagrams` (istruzioni nella voce
  del 12-11; RACCOMANDATO — fix reale di gate, verificato alla staging) OPPURE
  scarta la round: il gate failure riemerge alla prossima review.
- **Classe __pycache__ (nessuna entry nuova — cluster 0011+0012, parked)** — il
  validatore su tree Mac trova in questa run 2 nuove istanze: docx
  (`scripts/office/validators/__pycache__/__init__.cpython-314.pyc`) e xlsx
  (`scripts/office/__pycache__`). Con dashboards e math-pdf-to-md (tree Linux,
  cpython-315, non verificabili da Mac: artefatti gitignored + ssh Mac→Linux non
  configurato) la classe conta 4 skill. L'ask binaria parked copre ora tutta la
  classe; risposta sì = pulizia di tutte le istanze raggiungibili + validatore.
