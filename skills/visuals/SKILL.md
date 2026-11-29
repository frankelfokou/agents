---
name: visuals
description: |
  Come rendere una risposta o un documento leggibile a colpo d'occhio: scelta del
  tipo di diagramma Mermaid in base al contenuto (sequence, state, ER, class, C4,
  architecture, gantt, timeline, quadrant, sankey, xychart, mindmap, gitGraph,
  journey, block, requirement), palette semantica colori+emoji, tabelle e
  micro-visuali compatti, regole di contrasto verificate. Include `mmdcheck`,
  che valida un diagramma prima della consegna (lint + render + contrasto) e
  `theme.json`, il tema di riferimento. Usa questa skill quando devi produrre o
  revisionare una risposta, un report, una pagina di documentazione o un
  diagramma, o quando una figura risulta illeggibile. Impone che ogni figura e
  ogni affermazione porti numeri, unità, base di confronto e fonte, e fornisce
  gli strumenti di confronto (Δ, prima/dopo, baseline, indice, ranking,
  distribuzione, quadrant) da usare al posto della prosa.
---

# Skill: visuals — schemi, diagrammi e leggibilità

Regole operative per rendere comprensibile un contenuto complesso. Vale per le
risposte in chat, per i documenti (`README.md`, `AGENTS.md`, `REVIEW.md`) e per
le pagine web interne.

## 0. Regola zero: dati prima dei colori

Una figura senza numeri racconta un'opinione. Ogni visualizzazione e ogni
affermazione deve portare, dove ha senso:

| Campo | Esempio | Perché |
| --- | --- | --- |
| **valore + unità** | `26/26 backup ok`, `180 MB`, `1.3:1` | senza unità il numero non è verificabile |
| **base di confronto** | `prima: 12 s → dopo: 4 s (−67%)` | un valore solo non dice se è buono |
| **finestra temporale** | `dal 15 nov`, `ultime 24 h` | un dato senza data non è un dato |
| **numerosità** | `n=47 risposte`, `3 host` | distingue un caso da un campione |
| **fonte** | `journalctl -u rclone`, `~/.config/…`, `mmdcheck` | rende il dato ricontrollabile |
| **incertezza** | `non misurato`, `stima`, `±2` | dichiarare il buco vale più di un numero inventato |

Divieti:

- aggettivi senza misura: «lento», «molto», «significativo», «robusto» → vanno
  sostituiti da una misura o da un confronto
- percentuali senza base: `+30%` di cosa, su quale periodo
- medie senza dispersione: accanto alla media va la mediana o il massimo
- un solo campione presentato come regola

Struttura di ogni affermazione: **affermazione → misura → fonte → caveat**.

### Strumenti di confronto

| Strumento | Quando |
| --- | --- |
| tabella con colonna **Δ** (assoluto e %) | due o più configurazioni da paragonare |
| **prima / dopo** con data | una modifica già applicata |
| **baseline vs misurato** | verificare se un intervento ha funzionato |
| **indice** (valore / riferimento = 1.0) | confrontare grandezze con unità diverse |
| **ranking ordinato** con la metrica in chiaro | capire chi pesa di più |
| **distribuzione** (min · mediana · max · n) | quando la media nasconde il caso peggiore |
| **quadrant** impatto / sforzo | decidere fra più interventi |
| **sparkline** `▁▂▃▅▇` con i valori agli estremi | andamento in una riga |
| **sankey** con i quantitativi sui rami | dove finisce un totale |
| tabella **costo / beneficio** con soglia | scegliere se fare un lavoro |

Regola: se un numero può essere messo in tabella, non va in prosa.

## 1. Prima di disegnare: ordine del discorso

Un solo filo, nell'ordine in cui il lettore ha bisogno delle informazioni:

1. **contesto** — cosa ho guardato, in una riga
2. **cosa** — il risultato, schematizzato
3. **verifica** — come l'ho provato (comando, output, numero)
4. **resta aperto** — dubbi e incertezze, in fondo

Niente preamboli, niente frase-ponte ("ho verificato che…", "ecco cosa è
emerso…"): il contenuto viene prima.

## 2. Scelta del tipo di diagramma

| Se devo mostrare… | Tipo |
| --- | --- |
| chi parla con chi, in ordine | `sequenceDiagram` |
| un ciclo di vita con stati | `stateDiagram-v2` |
| tabelle e cardinalità | `erDiagram` |
| modello di dominio, API, tipi | `classDiagram` |
| architettura logica a livelli | `C4Context` / `C4Container` |
| infrastruttura con servizi reali | `architecture-beta` (o skill `diagrams` per le icone ufficiali) |
| tempi e dipendenze | `gantt` |
| cronologia senza durate | `timeline` |
| trade-off su due assi | `quadrantChart` |
| ripartizione di un totale | `pie` |
| metriche e serie | `xychart-beta` |
| flussi di quantità | `sankey-beta` |
| scomposizione di un concetto | `mindmap` |
| storia dei branch | `gitGraph` |
| attrito per fase | `journey` |
| pipeline a blocchi | `block-beta` |
| requisiti e loro verifica | `requirementDiagram` |
| passi, decisioni binarie | `flowchart` (**ripiego**, non default) |

Fuori da Mermaid:

- **tabella markdown** per i confronti valore per valore: primo tentativo, costa nulla
- **skill `diagrams`** (Python + Graphviz) quando servono le icone ufficiali AWS/Azure/GCP/K8s
- **skill `drawio`** quando il diagramma va modificato a mano dall'utente
- **ASCII in blocco codice** quando deve restare leggibile senza renderer

Regola: **un diagramma = un concetto**. Meglio tre figure piccole che una grande.

## 3. Palette semantica (fissa, mai decorativa)

| Marcatore | Significato | Hex |
| --- | --- | --- |
| 🟢 ✅ | ok, verificato | `#2f9e44` |
| 🟡 ⚠️ | attenzione, da verificare | `#f08c00` |
| 🔴 ❌ | rotto, errore | `#e03131` |
| 🔵 ℹ️ | informazione, contesto | `#1c7ed6` |
| ⚪ | opzionale, deprecato | `#868e96` |

In Mermaid il colore si dà **solo** con lo stroke, mai con un fill chiaro:

```mermaid
flowchart LR
    A["🟢 ok"] --> B["🟡 attenzione"] --> C["🔴 rotto"]
    classDef ok stroke:#2f9e44,stroke-width:3px
    classDef warn stroke:#f08c00,stroke-width:3px
    classDef bad stroke:#e03131,stroke-width:3px
    class A ok
    class B warn
    class C bad
```

## 4. Contenuto compatto leggibile senza renderer

| Tipo | Esempio |
| --- | --- |
| barra | `████████░░ 80%` |
| sparkline | `▁▂▃▅▇` |
| albero | `├── └── │` |
| esiti | `✔ 12 · ✖ 2 · ⚠ 1` |
| badge | `[ OK ]` `[ WIP ]` `[ KO ]` |

## 5. Trappole verificate (non ipotesi)

| Problema | Fatto | Rimedio |
| --- | --- | --- |
| `style X fill:#chiaro` senza `color` | testo del tema chiaro su fondo chiaro, **1.3:1** | `stroke` colorato, oppure `fill:…,color:#1e1e1e` |
| `mindmap` | la radice `root((testo))` è grigio chiaro con testo chiaro | usare `root[testo]` |
| `sankey-beta` su dark | le bande diventano quasi nere | fondo chiaro o 2-3 flussi corti |
| `\n` in un'etichetta | non va a capo, esce il carattere | `<br/>` |
| etichetta oltre ~40 caratteri | il nodo si allarga e il testo si perde | spezzare con `<br/>` |
| tema `base` passato a `mmdc -t` | `mmdc` accetta solo `default/forest/dark/neutral` | mettere `theme` **dentro** il file `-c` |

## 6. Verifica prima della consegna

```bash
~/.agents/skills/visuals/mmdcheck diagramma.mmd          # exit 1 = c'è un errore
~/.agents/skills/visuals/mmdcheck --keep d.mmd           # tiene d.png per ispezione
~/.agents/skills/visuals/mmdcheck --quiet *.mmd          # solo gli errori
```

Fa quattro controlli:

1. **lint** — `fill` chiaro senza `color`, `\n` nei label, etichette troppo lunghe, troppi nodi in un flowchart
2. **dati** — se nessuna etichetta contiene un numero, avvisa: aggiungi valore, unità e fonte, oppure scrivi `%% nodata` per un diagramma concettuale
3. **render** con `mmdc` e il `theme.json` di questa skill: un parse error è un errore
4. **contrasto** globale del PNG renderizzato (informativo: ≥ 4.5:1)

Il contrasto è **globale**: non vede un nodo chiaro dentro un diagramma scuro.
Quel caso lo copre il lint (regola 1). Se il PNG va guardato davvero, `--keep` e
poi aprire l'immagine.

### Tema

`theme.json` è il tema di riferimento (sfondo `#1e1e1e`, testo `#e6e6e6`,
font 18px, palette semantica sotto la chiave `palette`). Per un diagramma con
colori propri, mettere in testa al `.mmd`:

```
%%{init: {'themeVariables': {'fontSize':'20px'}}}%%
```

## 7. Capacità del client (OpenCode desktop 2.4.2)

| Elemento | Supportato |
| --- | --- |
| Mermaid, tutti i tipi (anche `block-beta`, `architecture-beta`, `sankey`, `xychart`) | ✔ |
| emoji native, anche nelle etichette dei diagrammi | ✔ |
| HTML inline sanitizzato (`kbd`, `mark`, `sub`, `sup`, `details`/`summary`, `progress`) | ✔ |
| formule KaTeX: `$…$`, `\(…\)`, `$$…$$` | ✔ (`trust:false`, niente `\href`/`\includegraphics`) |
| footnote markdown | ✖ |
| icone FontAwesome in Mermaid | ✖ → usare emoji |

## 8. Errori da non fare

- tre livelli di evidenza sulla stessa informazione (emoji + colore + parola): uno basta
- emoji in mezzo a una frase o due marcatori sulla stessa riga
- colore da solo senza la parola che lo spiega
- risposta di sole immagini senza una riga di sintesi in testo
- diagramma grande con dodici concetti: va spezzato
