# ~/.agents

Fonte unica, versionata su GitHub, degli elementi **cross-agent** delle mie macchine: skill, memoria globale e gli strumenti che la sincronizzano.

## Struttura

```
~/.agents/
├── README.md            # questo file
├── SKILLS.md            # convenzioni, fonti, adattamenti, dipendenze
├── validate-skill.py    # verifica il formato delle skill
├── .gitattributes       # merge=union su memory/MEMORY.md
├── memory/              # memoria globale dell'agente (L1 in git, L2 locale)
│   ├── MEMORY.md        # L1: fatti stabili, iniettata nel prompt
│   ├── global.db        # L2: SQLite/FTS5, locale, ignorata da git
│   └── global.<host>.ndjson   # specchio L2 della macchina, in git
├── tools/
│   ├── mem-sync         # esporta/importa lo specchio L2 e fonde
│   └── tests/test_mem_sync.py   # test esaustivi della fusione
└── skills/
    └── <id>/
        └── SKILL.md
```

`skills/` contiene **solo cartelle di skill**. Niente README, script o file di servizio: opencode registrerebbe `skills/README.md` come skill `README`.

`memory/` è lo scope **globale** del server MCP `memory`: `MEMORY.md` è il livello L1 (poche righe, sempre nel prompt, condivise tra le macchine via git), `global.db` è il livello L2 (archivio cercabile, locale alla macchina). La memoria di **progetto** vive invece in `<progetto>/.agents/memory/` e nasce con `opencode-memory-server init --project` o alla prima scrittura, se il progetto contiene `.agents/` o `openspec/`.

## Cosa è cross-compatibile

| Elemento | Percorso | Chi lo legge |
|---|---|---|
| Skill | `skills/<id>/SKILL.md` | opencode, Codex e Cursor da `~/.agents/skills/`; Claude Code e Copilot da una cartella propria |

Lo standard è [Agent Skills](https://agentskills.io/specification): frontmatter con `name` (kebab-case, uguale al nome della cartella) e `description` che spiega **quando** usare la skill.

Claude Code e Copilot non leggono `~/.agents/skills`. Se servono anche lì, un symlink per skill:

```bash
mkdir -p "$HOME/.claude/skills" "$HOME/.copilot/skills"
for d in ~/.agents/skills/*/; do
  ln -sfn "$d" "$HOME/.claude/skills/$(basename "$d")"
  ln -sfn "$d" "$HOME/.copilot/skills/$(basename "$d")"
done
```

## Nuova macchina

```bash
git clone git@github.com:frankelfokou/agents.git ~/.agents
python3 ~/.agents/validate-skill.py
```

Nessun altro passaggio: `~/.agents/skills/` è già un percorso di scoperta globale di opencode, Codex e Cursor.

## Skill dentro un progetto (opzionale)

Le skill globali sono già disponibili senza symlink. Se un progetto deve
versionare le proprie skill sotto `.agents/skills/`, crea `.agents/` come
directory reale e linka le singole skill:

```bash
mkdir -p .agents/skills
ln -s ~/.agents/skills/<id> .agents/skills/<id>
```

**Non** symlinkare l'intera directory (`.agents -> ~/.agents`): renderebbe
`.agents/memory/` uguale alla memoria globale. Il server `memory` rifiuta di
inizializzare la memoria di progetto su un `.agents` symlinkato.

## Verifica

```bash
python3 validate-skill.py
```

Controlla `SKILL.md`, frontmatter, coerenza `name`/cartella, link relativi e path di altre macchine.

## Cosa non c'è (di proposito)

Sub-agent, comandi, istruzioni con `applyTo`, hook, plugin e temi non hanno uno standard condiviso: restano nelle cartelle native di ogni agente (`~/.config/opencode/`, `~/.claude/`, `~/.codex/`, `.cursor/`, `.github/`). Le istruzioni portabili, se serviranno, si scrivono in `AGENTS.md`.
