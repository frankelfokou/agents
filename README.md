# Cartella agenti condivisa

Questa cartella raccoglie le personalizzazioni per gli agenti AI usate nei progetti. Si trova in `~/.agents` ed è raggiungibile dai progetti tramite symlink `.agents`.

## Struttura

```
~/.agents/
├── README.md          # questo file
├── skills/            # competenze riutilizzabili (una cartella per skill, con SKILL.md)
├── hooks/             # script di automazione eseguiti prima/dopo azioni dell'agente
├── agents/            # definizioni di sub-agent specializzati
└── instructions/      # istruzioni riutilizzabili, applicabili per pattern di file
```

## Uso in un nuovo progetto

```bash
cd /percorso/nuovo-progetto
ln -s ~/.agents .agents
mkdir -p .agents-local/{skills,hooks,agents,instructions}
```

Il progetto eredita subito skills, hook e sub-agent condivisi e può aggiungere i propri elementi in `.agents-local/`.

## Convenzioni

- **skills/**: una sottocartella per skill, contenente `SKILL.md` con frontmatter YAML (`name`, `description`) e corpo Markdown con le istruzioni operative.
- **hooks/**: script eseguibili, con nome che indica il momento di esecuzione (es. `pre-commit.sh`, `post-edit.sh`). Devono essere idempotenti e non distruttivi.
- **agents/**: un file Markdown per sub-agent, con frontmatter (`name`, `description`, `tools`) e istruzioni operative.
- **instructions/**: file `*.instructions.md` con frontmatter `applyTo` per applicare regole a specifici pattern di file.
- **Documentazione dei progetti**: ogni progetto mantiene in radice `AGENTS.md` (dettagli tecnici per l'agente, con diagrammi Mermaid) e `README.md` (guida per chi usa il progetto); se `AGENTS.md` cresce troppo, i dettagli vanno nella cartella `AGENTS-D/`. Criteri e verifica in `instructions/documentazione-progetto.instructions.md`.

## Nota sullo standard

`AGENTS.md` è lo standard aperto per le istruzioni agli agenti: Markdown semplice, senza campi obbligatori, con file annidati per sottoprogetti e precedenza al file più vicino al file modificato. La cartella `.agents` con skills, hooks e sub-agent è una convenzione aggiuntiva, non parte dello standard AGENTS.md.
