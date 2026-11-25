---
name: diagrams
description: |
  Draw cloud and infrastructure architecture diagrams as Python code with the `diagrams`
  library (mingrammer), rendered by Graphviz: AWS, Azure, GCP, Kubernetes, on-premises,
  SaaS, programming frameworks, C4. Use when the user wants an architecture diagram with
  real service icons, a diagram that lives in version control and regenerates from a
  script, or an existing architecture described as code. Not for logical flows or
  sequence diagrams (use the mermaid skill) and not for hand-positioned, hand-editable
  drawings (use the drawio skill).
license: MIT (diagrams, mingrammer)
---

# Diagrams: architetture come codice

`diagrams` disegna architetture cloud in Python: si descrivono nodi, cluster e archi, Graphviz calcola il layout e il risultato è un PNG/SVG/PDF riproducibile e versionabile. Non gestisce risorse cloud: produce solo il disegno.

## Quando usarla

| Situazione | Skill giusta |
|---|---|
| Architettura AWS/Azure/GCP/K8s con le icone ufficiali dei servizi | questa |
| Il diagramma deve rigenerarsi da uno script, dentro il repository | questa |
| Flusso logico, sequenza, stati, ER | `mermaid` |
| Disegno da rifinire a mano, forme libere, mockup | `drawio` |

## Esempio minimo

```python
from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import EC2
from diagrams.aws.database import RDS
from diagrams.aws.network import ELB
from diagrams.onprem.client import Users

with Diagram("Web service", filename="web-arch", outformat=["png", "svg"], show=False):
    users = Users("utenti")
    with Cluster("VPC"):
        lb = ELB("load balancer")
        with Cluster("app"):
            app = [EC2("app-1"), EC2("app-2")]
        db = RDS("postgres")
    users >> lb >> app[0]
    lb >> app[1]
    app[0] >> Edge(label="SQL", color="firebrick") >> db
    app[1] >> db
```

```bash
python3 web-arch.py    # scrive web-arch.png e web-arch.svg, senza aprire nulla
```

## API che serve davvero

```python
Diagram(
    name="titolo",
    filename="nome-file",          # senza estensione: la aggiunge outformat
    outformat="png",               # oppure ["png", "svg", "pdf"]
    direction="LR",                # LR, RL, TB, BT
    curvestyle="ortho",            # ortho, spline, line, polyline
    show=False,                    # apre il file nel visualizzatore di sistema
    strict=False,
    graph_attr={"splines": "ortho", "nodesep": "0.8", "ranksep": "1.2", "fontsize": "20"},
    node_attr={"fontsize": "12"},
    edge_attr={"color": "gray40"},
)

Cluster("nome", direction="TB", graph_attr={"bgcolor": "lightgrey"})
Edge(label="HTTPS", color="firebrick", style="dashed", forward=True, reverse=False, **attrs)
```

- `>>` e `<<` creano archi; `-` crea un collegamento senza freccia. `a >> [b, c] >> d` concatena.
- `Edge` come operando: `a >> Edge(label="x") >> b`.
- I nomi dei nodi sono classi CamelCase dentro `diagrams.<provider>.<gruppo>`; per trovarli usa lo script della skill (sotto).
- Icona personalizzata: `from diagrams.custom import Custom; Custom("label", "logo.png")` (PNG quadrato, sfondo trasparente).

## Trovare i nodi

```bash
python3 ~/.agents/skills/diagrams/scripts/nodes.py aws.compute
python3 ~/.agents/skills/diagrams/scripts/nodes.py aws.compute lambda
python3 ~/.agents/skills/diagrams/scripts/nodes.py --providers
```

`--providers` elenca i provider disponibili; il secondo argomento filtra per sottostringa (case-insensitive). Il nome del modulo è lo stesso che si importa: `diagrams.aws.compute`.

## Trappole

- **`show=True` è il default**: apre il file con il visualizzatore del sistema e in un agente resta appeso o ruba il focus. Passa sempre `show=False`.
- **`filename` senza estensione**: `filename="web.png"` produce `web.png.png`.
- **`dot` di Graphviz deve essere nel PATH**: è installato (`/opt/homebrew/bin/dot`). Se manca, l'errore arriva alla fine del blocco `with`, non all'import.
- **Il render avviene all'uscita dal `with`**: un'eccezione dentro il blocco lascia il file a metà o non lo scrive affatto. Verifica che il file esista e non sia vuoto.
- **Layout non deterministico**: Graphviz decide le posizioni. Per orientare il disegno agisci su `direction`, `ranksep`, `nodesep`, `graph_attr` e sull'ordine di creazione, non sulle coordinate.
- **Cluster annidati**: il `direction` del cluster vince su quello del diagramma; con `TB` dentro un `LR` i nodi si dispongono in verticale.
- **Etichette lunghe**: `\n` va bene nelle label; evita caratteri che Graphviz interpreta come markup (`<`, `>`), o passa `graph_attr={"nojustify": "true"}` e nomi semplici.
- **Nodi non elencati**: alcuni servizi nuovi mancano nella versione installata (0.25.1). In quel caso usa il nodo generico più vicino (`diagrams.generic.*`) o `Custom` con l'icona ufficiale, invece di inventare un import che non esiste.

## Dipendenze

`diagrams` 0.25.1 (pip, user-site) e Graphviz (`dot`):

```bash
brew install graphviz
python3 -m pip install --user --break-system-packages diagrams
```

Verifica: `python3 -c "from importlib.metadata import version; print(version('diagrams'))" && dot -V`.

## Fonte

Skill scritta in questa cartella sulla documentazione ufficiale di [mingrammer/diagrams](https://diagrams.mingrammer.com) (MIT), verificata contro la versione installata 0.25.1.
