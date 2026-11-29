# ~/.agents

Fonte unica, versionata su GitHub, degli elementi **cross-agent** delle mie macchine. Oggi contiene solo le skill.

## Struttura

```
~/.agents/
├── README.md            # questo file
├── SKILLS.md            # convenzioni, fonti, adattamenti, dipendenze
├── validate-skill.py    # verifica il formato delle skill
├── memory/              # memoria globale dell'agente (L1 in git, L2 locale)
│   ├── MEMORY.md        # L1: fatti stabili, iniettata nel prompt
│   └── global.db        # L2: SQLite/FTS5, locale, ignorata da git
└── skills/
    └── <id>/
        └── SKILL.md
```

`skills/` contiene **solo cartelle di skill**. Niente README, script o file di servizio: opencode registrerebbe `skills/README.md` come skill `README`.

`memory/` è lo scope **globale** del server MCP `memory`: `MEMORY.md` è il livello L1 (poche righe, sempre nel prompt, condivise tra le macchine via git), `global.db` è il livello L2 (archivio cercabile, locale alla macchina). La memoria di **progetto** vive invece in `<progetto>/.agents/memory/` e si crea con `opencode-memory-server init --project`.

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

## Uso in un progetto (opzionale)

```bash
cd /percorso/progetto
link-agents          # crea ./.agents -> ~/.agents
```

Serve solo per rendere visibili le skill a livello di repository (`.agents/skills`) agli agenti che lo leggono. Le skill globali sono già disponibili senza symlink.

**Attenzione**: un symlink `.agents -> ~/.agents` rende `.agents/memory/` uguale alla memoria globale. In un progetto che deve avere anche una memoria di progetto, non usare `link-agents`: crea `.agents/` come directory reale e linka le singole skill (`ln -s ~/.agents/skills/<id> .agents/skills/<id>`). Il server `memory` rifiuta di inizializzare la memoria di progetto su un `.agents` symlinkato.

## Verifica

```bash
python3 validate-skill.py
```

Controlla `SKILL.md`, frontmatter, coerenza `name`/cartella, link relativi e path di altre macchine.

## Cosa non c'è (di proposito)

Sub-agent, comandi, istruzioni con `applyTo`, hook, plugin e temi non hanno uno standard condiviso: restano nelle cartelle native di ogni agente (`~/.config/opencode/`, `~/.claude/`, `~/.codex/`, `.cursor/`, `.github/`). Le istruzioni portabili, se serviranno, si scrivono in `AGENTS.md`.
