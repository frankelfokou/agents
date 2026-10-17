# Sub-agents

Definizioni di agenti specializzati, richiamabili per task circoscritti.

## Formato

Un file Markdown per sub-agent, con frontmatter:

```markdown
---
name: nome-agente
description: Cosa fa e quando usarlo.
tools: [read, search, edit]
---

# Titolo

Istruzioni operative dell'agente.
```

## Regole

- La `description` deve indicare chiaramente quando l'agente va scelto.
- Limitare i `tools` al minimo necessario.
- Un sub-agent deve avere un perimetro di responsabilità esplicito.
