---
name: diagrams
description: >-
  Punto d'ingresso per diagrammi. Architettura cloud/infra come codice Python
  (`diagrams`, Graphviz): AWS, Azure, GCP, Kubernetes, on-prem, SaaS, C4, con
  icone ufficiali e PNG/SVG deterministici. Per diagrammi editoriali/brand,
  slide, o tipi come quadrant, Wardley, sankey, gantt, journey, UML, ER,
  sequence usa la skill `diagram-design`; per flussi in markdown `mermaid`.
license: MIT (diagrams, mingrammer)
---

# Diagrams: architetture come codice

`diagrams` disegna architetture cloud in Python: si descrivono nodi, cluster e archi, Graphviz calcola il layout e il risultato è un PNG/SVG/PDF riproducibile e versionabile. Non gestisce risorse cloud: produce solo il disegno.

## 0. Routing: dove va, poi cosa è

La `description` fa il routing a monte. Questa tabella serve quando sei già qui e il caso non è ovvio. **La prima domanda è dove finisce il diagramma, non che tipo è.**

| Dove va | Prima scelta | Se il tipo non esiste lì |
|---|---|---|
| **Risposta in chat** (openCode) | **`mermaid`** in un blocco di codice, tema scuro di `visuals/theme.json` | niente SVG inline: il client sanitizza l'HTML a `kbd`/`mark`/`details`. Per un tipo che mermaid non ha, si genera un PNG e lo si mostra come file |
| **Documento `.md`** (README, nota, AGENTS.md, issue) | **`mermaid`**: testo nel file, zero file esterni, lo rendono GitHub/Obsidian/VS Code | file **esterno** referenziato (`![](x.svg)`); SVG inline solo se il renderer lo accetta (Obsidian e VS Code sì, GitHub e il client OpenCode no) |
| Repo che deve rigenerarsi (CI, PR, più macchine) | **questa**: il `.py` è il sorgente e sta nel diff, PNG deterministico | `diagram-design` + export SVG |
| Pubblicazione: blog, slide, executive, palette del brand | **`diagram-design`** | — |
| Forme libere da rifinire a mano, mockup | **`drawio`** | — |

Poi, per tipo:

| Cosa devi disegnare | Strumento | Come |
|---|---|---|
| Architettura AWS/Azure/GCP/K8s/onprem con le icone ufficiali dei servizi | **questa** | script Python, PNG/SVG |
| Diagramma editoriale da pubblicare, con i check geometrici | **`diagram-design`** | `skill(id="diagram-design")`, HTML+SVG |
| Tipi che `diagrams` non ha: quadrant, Wardley, sankey, gantt, journey, service blueprint, UML class, ER, event modeling, heatmap | **`diagram-design`** | `references/type-<nome>.md` |
| Ridisegnare in stile un Mermaid/draw.io/PlantUML/Excalidraw esistente | **`diagram-design`** | comandi `import-*` |
| Flusso, sequenza, stati, ER, quadrant, sankey, timeline, journey, gantt, mindmap, kanban, xychart dentro un `.md` | **`mermaid`** | 15 tipi verificati con `mmdc` 11.x |
| Forme libere a mano | **`drawio`** | `.drawio` editabile |

Regole:

- **Un diagramma, un solo strumento.** Non ritoccare a mano un export: rigenera dalla sorgente.
- **In chat la figura spiega, non decora**: una per concetto, ≤10 nodi e ≤12 archi, titolo dentro il diagramma quando serve contesto. Se il concetto si dice in una frase, niente figura.
- **`README.md` e note non portano binari.** In un `.md` il default è `mermaid`; un PNG esterno si aggiunge solo quando mermaid non ha il tipo, e si dice il perché.
- Se il contesto non è dichiarato, chiedi: *«va in un `.md`, in un repo da rigenerare, o va pubblicato?»*
- `diagram-design` è installata da npx: **non modificarne i file**, `npx skills update diagram-design -g -y` li sovrascrive.

Pesi misurati (stesso diagramma, 6 nodi, 8 dic 2026): sorgente mermaid **1,1 KB** di testo → SVG 18,5 KB senza riferimenti esterni; `diagrams` → PNG 98 KB (portabile) e SVG 10,2 KB *non* portabile; `diagram-design` → SVG 9,3 KB con `--system-fonts`.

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
- **Determinismo misurato**: due render identici danno lo stesso PNG (sha256 uguale) ma l'SVG differisce di pochi byte, perché Graphviz genera un id casuale nel `<title>`. Per un confronto byte-a-byte usa il PNG.
- **Cluster annidati**: il `direction` del cluster vince su quello del diagramma; con `TB` dentro un `LR` i nodi si dispongono in verticale.
- **Etichette lunghe**: `\n` va bene nelle label; evita caratteri che Graphviz interpreta come markup (`<`, `>`), o passa `graph_attr={"nojustify": "true"}` e nomi semplici.
- **Nodi non elencati**: alcuni servizi nuovi mancano nella versione installata (0.25.1). In quel caso usa il nodo generico più vicino (`diagrams.generic.*`) o `Custom` con l'icona ufficiale, invece di inventare un import che non esiste.
- **Label lunghe sotto il nodo**: il testo si allarga oltre l'icona e in un cluster vicino collide con l'etichetta successiva. Accorcia (`global.ndjson` invece di `memory/global.<host>.ndjson`) o metti il dettaglio in `Edge(label=...)`.
- **L'SVG prodotta non è portabile**: Graphviz scrive le icone come `xlink:href="/home/<utente>/.local/lib/python3.x/site-packages/diagrams/.../resources/..."`, percorsi assoluti. Su un'altra macchina e dentro un documento l'SVG mostra i riquadri vuoti: per condividere o incorporare usa il **PNG**.
- **Il titolo del diagramma va in `Diagram(name=...)`**, altrimenti Graphviz usa il nome del file e in basso compare `memsync-cloud`.

## Dipendenze

`diagrams` 0.25.1 (pip, user-site) e Graphviz (`dot`):

```bash
brew install graphviz
python3 -m pip install --user --break-system-packages diagrams
```

Verifica: `python3 -c "from importlib.metadata import version; print(version('diagrams'))" && dot -V`.

## Fonte

Skill scritta in questa cartella sulla documentazione ufficiale di [mingrammer/diagrams](https://diagrams.mingrammer.com) (MIT), verificata contro la versione installata 0.25.1. La sezione §0 è stata aggiunta qui: `diagram-design` resta un pacchetto esterno gestito da npx.
