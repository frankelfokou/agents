---
id: 9
title: "Four integration moves for AI-coding/AI-systems principles: promptfoo MCP, superpowers cut of two, house rules (iron laws, ban-list, converge, eval-driven)"
status: actioned
type: internal
skill: [test-driven-development, verification-before-completion]
proposes_skill: []
target_file: ["~/.config/opencode/opencode.json", "~/.config/opencode/AGENTS.md"]
siblings_checked: "superpowers library (skills.sh obra/superpowers, 15 skill): test-driven-development e verification-before-completion incluse; le altre 13 escluse (writing-plans, requesting-code-review, subagent-driven-development e simili collidono con la metodologia builder/planner/reviewer/openspec di casa — due procedure sullo stesso trigger sono procedure in conflitto); systematic-debugging esclusa (la disciplina root-cause e' gia coperta dal protocollo avversario per i problemi ricorrenti, ~/.agents/tools/adversarial-plan)"
area: "qualita' del codice prodotto: TDD, verifica, ban anti-pattern, converge, eval"
date: 2026-12-11
session_context: "Ricerca su richiesta utente (n=4 fonti verificate: promptfoo, SpecKit, instructor, superpowers) e implementazione delle 4 mosse concordate"
parked_until:
resolved: 2026-12-11
resolution: "test-driven-development: applied (npx + iron law in AGENTS.md); verification-before-completion: applied (npx + iron law); il resto nelle regole AGENTS.md (ban-list, converge, eval-driven) e nel server MCP promptfoo in opencode.json, attivo al prossimo service restart"
reference: "~/.config/opencode/AGENTS.md (sezione Qualita' del codice prodotto) e opencode.json (server MCP promptfoo)"
commands_verified: "run: npx -y promptfoo@latest --version → 0.127.0 (Node 22.23.4 compatibile); run: npx skills add obra/superpowers con 2 --skill → entrambe copied; run: chezmoi apply → promptfoo a riga 50 di opencode.json, 3 marcatori regole in AGENTS.md, nessun conflitto sync; run: skill-doctor → verification-before-completion 225 B/step, test-driven-development 79 B/step; NOT RUN: il server MCP promptfoo in sessione — carica al prossimo opencode service restart (verifica: opencode api GET /api/mcp deve listarlo)"
next_actor:
use_evidence:
escalated:
---

**Issue:** dei 10 principi AI-coding/AI-systems portati dall'utente, la stack
ne copriva 6 (spec-driven via OpenSpec, contesto disciplinato e misurato con
skill-doctor, iterazioni scoped, privilegio minimo con deny verificati,
modularita'/MCP nativi, regola test-obbligatori) ma senza enforcement di
disciplina; restavano 4 gap: eval (nessuna suite), structured outputs (nessuno
standard), ban-list ownership (non codificata), e il ciclo spec→codice senza
converge formale.

**Suggested improvement:** (attuato, 4 mosse) (1) promptfoo 0.127.0 come
server MCP stdio in opencode.json: 14 tool per eval/redteam/generazione
dataset + provider MCP per testare i server MCP di casa; convenzione
promptfooconfig.yaml + golden dataset in evals/ per ogni progetto con LLM in
pipeline. (2) superpowers tagliata a 2: test-driven-development +
verification-before-completion via npx (lock separato), con le 3 iron laws
assorbite come regole AGENTS.md. (3) sezione Qualita' in AGENTS.md: iron
laws, ban-list (fallback silenziosi, catch-all, shim — ognuna mappata alla
regola linter che la becca), converge pre-archive adattato a OpenSpec,
standard structured outputs (pydantic/instructor py, zod ts, JSON Schema
contratto). (4) SpecKit scartato come fork di OpenSpec; del suo valore resta
il pattern converge, assorbito.

**Principle:** adopt the missing discipline from an established methodology
by installing only the skills that don't collide with the house flow, and
absorb the rest as rules — two procedures firing on the same trigger are
conflicting procedures, not redundant safety.
