---
name: mermaid
description: >-
  Diagrammi Mermaid: flowchart, sequence, class, ER, state, C4, gantt, timeline,
  journey, mindmap, quadrant, gitGraph, pie; sintassi, temi, render SVG/PNG/PDF
  con `mmdc`.
---

# Mermaid Diagramming

<!-- adattamento-opencode: skill adattata per opencode su macOS; riapplicare dopo un aggiornamento upstream -->
## Ambiente locale (opencode, macOS)

Il resto del file viene da softaworks/agent-toolkit. Qui valgono queste regole:

- **Niente resa inline**: la TUI di opencode non mostra Mermaid. Scrivi il `.mmd` e rendilo in un file; poi aprilo con `open diagram.svg`.
- `mmdc` (Mermaid CLI 12.2, Mermaid 11.x) è installato globalmente e funziona offline: `mmdc -i diagram.mmd -o diagram.svg`. Opzioni utili: `-t dark`, `-b transparent`, `-s 2` (scala), `-o out.pdf`.
- **Validare = renderizzare.** Se la sintassi è rotta `mmdc` esce con codice ≠ 0 e stampa `Parse error on line N`. Esegui sempre il render prima di consegnare, anche quando l'output richiesto è solo il sorgente.
- Diagrammi dentro un `.md` (AGENTS.md, README): `mmdc -i doc.md -o doc.md` rigenera i blocchi come immagini `doc-1.svg`, `doc-2.svg` e riscrive i link; per la sola validazione usa `-o /tmp/check.md`.
- La versione di Mermaid è quella di `mmdc` (11.x): `layout: elk` e i temi `neo`/`redux` esistono solo se la CLI li accetta (`mmdc -t neo`), altrimenti restano sul default.
- I path relativi (`references/...`) partono dalla cartella di questa skill.

Create professional software diagrams using Mermaid's text-based syntax. Mermaid renders diagrams from simple text definitions, making diagrams version-controllable, easy to update, and maintainable alongside code.

## Core Syntax Structure

All Mermaid diagrams follow this pattern:

```mermaid
diagramType
  definition content
```

**Key principles:**
- First line declares diagram type (e.g., `classDiagram`, `sequenceDiagram`, `flowchart`)
- Use `%%` for comments
- Line breaks and indentation improve readability but aren't required
- Unknown words break diagrams; parameters fail silently

## Diagram Type Selection Guide

**Choose the right diagram type:**

1. **Class Diagrams** - Domain modeling, OOP design, entity relationships
   - Domain-driven design documentation
   - Object-oriented class structures
   - Entity relationships and dependencies

2. **Sequence Diagrams** - Temporal interactions, message flows
   - API request/response flows
   - User authentication flows
   - System component interactions
   - Method call sequences

3. **Flowcharts** - Processes, algorithms, decision trees
   - User journeys and workflows
   - Business processes
   - Algorithm logic
   - Deployment pipelines

4. **Entity Relationship Diagrams (ERD)** - Database schemas
   - Table relationships
   - Data modeling
   - Schema design

5. **C4 Diagrams** - Software architecture at multiple levels
   - System Context (systems and users)
   - Container (applications, databases, services)
   - Component (internal structure)
   - Code (class/interface level)

6. **State Diagrams** - State machines, lifecycle states
7. **Git Graphs** - Version control branching strategies
8. **Gantt Charts** - Project timelines, scheduling
9. **Pie/Bar Charts** - Data visualization

## Quick Start Examples

### Class Diagram (Domain Model)
```mermaid
classDiagram
    Title -- Genre
    Title *-- Season
    Title *-- Review
    User --> Review : creates

    class Title {
        +string name
        +int releaseYear
        +play()
    }

    class Genre {
        +string name
        +getTopTitles()
    }
```

### Sequence Diagram (API Flow)
```mermaid
sequenceDiagram
    participant User
    participant API
    participant Database

    User->>API: POST /login
    API->>Database: Query credentials
    Database-->>API: Return user data
    alt Valid credentials
        API-->>User: 200 OK + JWT token
    else Invalid credentials
        API-->>User: 401 Unauthorized
    end
```

### Flowchart (User Journey)
```mermaid
flowchart TD
    Start([User visits site]) --> Auth{Authenticated?}
    Auth -->|No| Login[Show login page]
    Auth -->|Yes| Dashboard[Show dashboard]
    Login --> Creds[Enter credentials]
    Creds --> Validate{Valid?}
    Validate -->|Yes| Dashboard
    Validate -->|No| Error[Show error]
    Error --> Login
```

### ERD (Database Schema)
```mermaid
erDiagram
    USER ||--o{ ORDER : places
    ORDER ||--|{ LINE_ITEM : contains
    PRODUCT ||--o{ LINE_ITEM : includes

    USER {
        int id PK
        string email UK
        string name
        datetime created_at
    }

    ORDER {
        int id PK
        int user_id FK
        decimal total
        datetime created_at
    }
```

## Detailed References

For in-depth guidance on specific diagram types, see:

- **[references/class-diagrams.md](references/class-diagrams.md)** - Domain modeling, relationships (association, composition, aggregation, inheritance), multiplicity, methods/properties
- **[references/sequence-diagrams.md](references/sequence-diagrams.md)** - Actors, participants, messages (sync/async), activations, loops, alt/opt/par blocks, notes
- **[references/flowcharts.md](references/flowcharts.md)** - Node shapes, connections, decision logic, subgraphs, styling
- **[references/erd-diagrams.md](references/erd-diagrams.md)** - Entities, relationships, cardinality, keys, attributes
- **[references/c4-diagrams.md](references/c4-diagrams.md)** - System context, container, component diagrams, boundaries
- **[references/architecture-diagrams.md](references/architecture-diagrams.md)** - Cloud services, infrastructure, CI/CD deployments
- **[references/advanced-features.md](references/advanced-features.md)** - Themes, styling, configuration, layout options

## Best Practices

1. **Start Simple** - Begin with core entities/components, add details incrementally
2. **Use Meaningful Names** - Clear labels make diagrams self-documenting
3. **Comment Extensively** - Use `%%` comments to explain complex relationships
4. **Keep Focused** - One diagram per concept; split large diagrams into multiple focused views
5. **Version Control** - Store `.mmd` files alongside code for easy updates
6. **Add Context** - Include titles and notes to explain diagram purpose
7. **Iterate** - Refine diagrams as understanding evolves

## Configuration and Theming

Configure diagrams using frontmatter:

```mermaid
---
config:
  theme: base
  themeVariables:
    primaryColor: "#ff6b6b"
---
flowchart LR
    A --> B
```

**Available themes:** default, forest, dark, neutral, base. `mmdc` 12 also accepts `neo`, `neo-dark`, `redux`, `redux-dark`, `redux-color`, `redux-dark-color`.

**Layout options:**
- `layout: dagre` (default) - Classic balanced layout
- `layout: elk` - Advanced layout for complex diagrams (needs the ELK layout package registered; `mmdc` may ignore it and fall back to dagre)

**Look options:**
- `look: classic` - Traditional Mermaid style
- `look: handDrawn` - Sketch-like appearance

### Look editoriale: due contesti, due palette

In un `.md` il diagramma deve restare **testo**: niente file esterni, niente immagini. Il tema default (lavanda `#ECECFF`) è leggibile ma generico; il look sobrio dipende da dove finisce il diagramma. Testato con `mmdc` 11.x l'8/12/2026.

**1. Risposta in chat opencode → tema scuro** (`theme.json` della skill `visuals`), perché il client è scuro e un blocco chiaro dentro la chat stona. Vale **quando mermaid è lo strumento giusto** per il concetto: se il diagramma merita l'editoriale di `diagram-design`, si mostra l'immagine nel pannello laterale invece di degradarlo a flowchart. Nel blocco mermaid:

```
classDef foc stroke:#e03131,stroke-width:2px
class <nodo-focale> foc
```

Solo `stroke`, **mai `color`** dentro `classDef`: forzare `color:#1e1e1e` come nel tema chiaro rende l'etichetta del nodo focale quasi invisibile sul fondo scuro (verificato a schermo: leggibilità crollata, poi corretta togliendo `color`).

Per il render di controllo: `mmdc -i x.mmd -o x.png -c ~/.agents/skills/visuals/theme.json -b "#1e1e1e" -s 2`.

**2. Documento chiaro (GitHub light, PDF) → frontmatter di palette**

````markdown
```mermaid
---
config:
  theme: base
  themeVariables:
    background: "#f5f5f5"
    primaryColor: "#ffffff"
    primaryBorderColor: "#4f5d75"
    primaryTextColor: "#2d3142"
    lineColor: "#4f5d75"
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "14px"
---
flowchart LR
    A["uno"] -->|evento| B["due"]
    classDef foc stroke:#bf4520,stroke-width:2px
    class B foc
```
````

Regole comuni: un solo nodo con `class`; etichette su due righe con `<br/>` invece di una riga lunga; validare sempre con `~/.agents/skills/visuals/mmdcheck file.mmd` prima di consegnare.

## Exporting and Rendering

**Rendering here** (Mermaid CLI installed, offline):

```bash
mmdc -i diagram.mmd -o diagram.svg          # SVG, the default choice
mmdc -i diagram.mmd -o diagram.png -b white -s 2
mmdc -i diagram.mmd -o diagram.pdf
mmdc -i diagram.mmd -o diagram.svg -t dark  # theme
```

**Native support elsewhere:**
- GitHub/GitLab - Automatically renders in Markdown
- VS Code - With Markdown Mermaid extension
- Notion, Obsidian, Confluence - Built-in support
- [Mermaid Live Editor](https://mermaid.live) - Online editor with PNG/SVG export, useful for debugging syntax
- Docker - `docker run --rm -v $(pwd):/data minlag/mermaid-cli -i /data/input.mmd -o /data/output.png`

## Common Pitfalls

- **Breaking characters** - Avoid `{}` in comments, use proper escape sequences for special characters
- **Syntax errors** - Misspellings break diagrams; validate syntax in Mermaid Live
- **Overcomplexity** - Split complex diagrams into multiple focused views
- **Missing relationships** - Document all important connections between entities

## When to Create Diagrams

**Always diagram when:**
- Starting new projects or features
- Documenting complex systems
- Explaining architecture decisions
- Designing database schemas
- Planning refactoring efforts
- Onboarding new team members

**Use diagrams to:**
- Align stakeholders on technical decisions
- Document domain models collaboratively
- Visualize data flows and system interactions
- Plan before coding
- Create living documentation that evolves with code
