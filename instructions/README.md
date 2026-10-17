# Instructions

Istruzioni riutilizzabili applicabili a specifici pattern di file.

## Formato

File `*.instructions.md` con frontmatter YAML:

```markdown
---
name: Nome istruzione
description: Quando questa istruzione è rilevante.
applyTo: '**/*.md'
---

# Titolo

Regole operative.
```

## Regole

- `applyTo` usa sintassi glob relativa alla radice del workspace.
- Usare `description` per il caricamento on-demand quando `applyTo` non è sufficiente.
- Evitare istruzioni duplicate o in contraddizione con `AGENTS.md`.
