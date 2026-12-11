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
