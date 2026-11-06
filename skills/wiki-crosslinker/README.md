# Wiki Crosslinker

Una guida semplice, prima che tecnica, per capire che cosa fa questa skill, come prende le decisioni e che cosa produce.

## In una frase

Immagina un bibliotecario che legge i tuoi appunti e, ogni volta che incontra un termine già spiegato altrove, aggiunge a margine un rimando: «questo concetto è descritto qui». Non riscrive il testo, non riassume, non corregge: aggiunge solo i rimandi.

Questa skill fa la stessa cosa con i documenti Markdown di una wiki.

## A chi serve

- A chi ha molti documenti collegati tra loro e vuole una rete di rimandi coerente, senza costruirla a mano.
- A chi vuole che ogni termine importante rimandi alla sua spiegazione una volta per sezione, senza raffiche di link ripetuti.
- A chi deve controllare che i link già presenti non puntino a file o sezioni inesistenti.

Non serve per riscrivere, riassumere, tradurre o generare contenuti nuovi.

## Glossario per chi non è tecnico

| Parola | Significato |
|---|---|
| **Markdown** | Formato di testo semplice usato per gli appunti: i titoli iniziano con `#`, gli elenchi con `-`, i link hanno una forma convenzionale. |
| **Link** | Rimando cliccabile verso un'altra pagina o un'altra parte dello stesso documento. |
| **Target** | La destinazione del link: un file, una sezione o una voce di glossario. |
| **Sezione** | La parte di documento che sta sotto un titolo, fino al titolo successivo. |
| **Ancora** | Il nome interno di una sezione, usato per puntarci un link. |
| **Termine** | Una parola o espressione che ha una destinazione: un titolo, una sezione, una voce di glossario. |
| **Occorrenza** | Una presenza del termine nel testo. |
| **Report** | Il file che elenca che cosa è stato linkato e che cosa è stato scartato, con il motivo. |
| **Frontmatter** | L'intestazione tecnica del file, tra due righe `---`, che contiene titolo e alias. |

## Come funziona, in breve

```mermaid
flowchart TD
    A["Documenti Markdown<br/>testo, titoli, glossario"] --> B["1. Riconoscere i termini<br/>titoli, sezioni, voci di glossario"]
    B --> C["2. Trovare le occorrenze<br/>confronto lessicale"]
    C --> D["3. Capire il significato<br/>confronto semantico"]
    D --> E{"Il termine è ambiguo<br/>o usato in un altro senso?"}
    E -- "sì" --> F["Scarta e annota<br/>nel report"]
    E -- "no" --> G["4. Applicare le regole<br/>sezione corrente, prima per sezione"]
    G --> H["5. Scrivere il link<br/>e produrre il report"]
```

Il punto importante: i passaggi 2 e 3 non sono alternativi. Il confronto lessicale e quello semantico lavorano **sempre insieme**.

## Le due lenti

```mermaid
flowchart LR
    T["Frase del documento"] --> L["Lente lessicale<br/>«questa parola è nel registro?»"]
    L --> S["Lente semantica<br/>«qui significa la stessa cosa?»"]
    S --> R["Decisione<br/>link sì o no"]
```

- La **lente lessicale** cerca le parole esatte. È veloce e trova tutte le occorrenze, ma da sola non distingue un termine tecnico da una parola comune usata per caso.
- La **lente semantica** confronta il significato della frase con il significato della destinazione. Serve a scegliere tra più destinazioni possibili e a scartare gli usi sbagliati.

Un esempio: «Piano» può essere un programma di pagamento oppure il piano di un edificio. La lente lessicale vede la stessa parola; quella semantica guarda le parole vicine e capisce che «primo piano del palazzo» non ha niente a che vedere con «piano di rientro rateale».

## Dove si può mettere un link

```mermaid
flowchart TD
    A["Riga del documento"] --> B{"È un titolo, un blocco di codice,<br/>una citazione o un blocco speciale?"}
    B -- "sì" --> C["Nessun link<br/>zona speciale"]
    B -- "no" --> D{"È la prima colonna<br/>di una tabella?"}
    D -- "sì" --> C
    D -- "no" --> E["Il link può essere inserito"]
```

| Zona | Link ammesso | Perché |
|---|---|---|
| Paragrafo di testo | sì | È il posto naturale di un rimando. |
| Voce di elenco | sì | Il rimando resta leggibile. |
| Grassetto o corsivo | sì | Il link vive dentro la formattazione inline. |
| Titolo | no | Un titolo non deve diventare un link. |
| Tabella, prima colonna | no | È l'etichetta della riga. |
| Tabella, altre colonne | sì | Il rimando resta leggibile. |
| Blocco di codice | no | Il codice non va modificato. |
| Citazione (`>`) | no | È una struttura speciale di blocco. |
| Blocco HTML o matematico | no | È una struttura speciale di blocco. |
| Link già presente | no | Non si sovrascrive un link esistente. |

## La regola della sezione e delle tabelle

Dentro una stessa sezione, se lo stesso termine punta più volte alla stessa destinazione, si linka **solo la prima occorrenza nel testo**. Le successive restano parole normali.

Per sezione si intende l'intervallo fra un header e il successivo, di qualunque livello: un `##`, un `###` o un `####` aprono tutti una nuova sezione. Anche una sotto-sezione è quindi una sezione a sé, con il proprio contatore: un link nella sezione padre non impedisce lo stesso link nella sotto-sezione.

```mermaid
flowchart TD
    A["Sezione «Pagamenti»"] --> B["Paragrafo 1<br/>«Il Rientro del debito…»<br/>link inserito"]
    A --> C["Paragrafo 2<br/>«Il Rientro è confermato…»<br/>nessun link"]
    A --> D["Paragrafo 3<br/>«Il Rientro…»<br/>nessun link"]
```

C'è anche una regola collegata: il testo di una sezione non rimanda al titolo della sezione stessa.

```mermaid
flowchart TD
    A["Sezione «Rientro»"] --> B["Testo: «Il Rientro è descritto qui»"]
    B --> C["Nessun link:<br/>è il titolo della sezione stessa"]
```

Titoli e blocchi speciali non contano come «prima occorrenza», perché in quelle zone non viene mai inserito un link.

Le tabelle, invece, hanno un contatore proprio: valgono come sezioni a sé. Un link nella prosa della sezione non impedisce lo stesso link in una tabella della stessa sezione, e ogni tabella conta separatamente. Dentro una tabella si linka una sola volta per destinazione, sempre dalla seconda colonna in poi.

```mermaid
flowchart TD
    A["Sezione Pagamenti"] --> B["Paragrafo: link a Rientro"]
    A --> C["Tabella 1: link a Rientro<br/>contatore separato, ammesso"]
    A --> D["Tabella 2: link a Rientro<br/>altro contatore, ammesso"]
    C --> E["Stessa tabella, riga successiva:<br/>nessun link, contatore già usato"]
```

## La verifica delle regole

Alla fine di ogni esecuzione la skill ricontrolla il testo e aggiunge al report la sezione **Violazioni delle regole**. In simulazione controlla il testo attuale; in scrittura controlla il testo appena salvato.

Le regole verificate sono cinque:

- nessun link nella prima colonna di una tabella;
- nessun link al titolo della sezione che lo contiene;
- un solo link per destinazione nella stessa sezione di prosa o nella stessa tabella;
- nessun link alla voce di glossario che definisce il termine;
- nessun link dentro un titolo.

Ogni violazione è elencata con file, riga, regola e dettaglio. La verifica non blocca l'esecuzione e non corregge il documento: serve a sapere che cosa resta da sistemare a mano. Le stringhe che sembrano link ma stanno dentro codice, frontmatter, HTML, matematica, didascalie o citazioni non sono link del documento e non vengono segnalate.

## Un esempio passo passo

Testo di partenza:

```markdown
## Pagamenti

Il Rientro del debito è pianificato per domani.

Il Rientro è stato confermato.
```

Dopo l'intervento:

```markdown
## Pagamenti

Il [Rientro](#rientro) del debito è pianificato per domani.

Il Rientro è stato confermato.
```

Che cosa è successo:

1. «Rientro» è un titolo di sezione registrato.
2. La prima occorrenza nella sezione «Pagamenti» ha superato i controlli.
3. La seconda occorrenza punta alla stessa destinazione nella stessa sezione: viene scartata e annotata nel report.
4. La frase nella sezione «Rientro» non viene linkata, perché punterebbe alla sezione in cui si trova.

## Che cosa produce

```mermaid
sequenceDiagram
    participant U as Utente
    participant S as Skill
    participant F as File Markdown
    participant R as Report
    U->>S: esegue la skill sulla cartella
    S->>F: legge i documenti
    S->>S: riconosce termini, occorrenze e sezioni
    S->>S: confronto lessicale e semantico
    S->>F: scrive i link, se non è in simulazione
    S->>S: verifica le regole sul testo
    S->>R: scrive crosslink-report.md
    S->>U: riepilogo nel terminale
```

La skill produce **solo** `crosslink-report.md`. Non crea file di diff o changelog.

### Come leggere il report

| Sezione del report | Che cosa contiene |
|---|---|
| Riepilogo | Numeri: file analizzati, link inseriti, scarti, link rotti, violazioni delle regole, termini ambigui. |
| Link inseriti | Elenco puntuale: file, riga, termine, destinazione. |
| Candidati scartati | Ogni occasione in cui un link sarebbe potuto nascere ma è stato bloccato, con il motivo. |
| Link rotti | Link già presenti che puntano a un file o a una sezione inesistente. |
| Violazioni delle regole | Link che non rispettano le regole: prima colonna, sezione corrente, duplicati, glossario, titoli. |
| Termini ambigui | Termini con più destinazioni possibili che il confronto non è riuscito a risolvere. |

## Come si usa

```bash
# 1. Simulazione: non scrive nulla nei documenti, ma produce il report
python3 scripts/crosslink.py <file-o-cartella> --dry-run --verbose

# 2. Scrittura effettiva
python3 scripts/crosslink.py <file-o-cartella>

# 3. Seconda esecuzione: deve inserire zero link
python3 scripts/crosslink.py <file-o-cartella>
```

### Riferimento dei parametri

| Parametro | Effetto |
|---|---|
| `target` | File `.md` oppure cartella analizzata ricorsivamente. |
| `--dry-run` | Calcola tutto e scrive il report, ma non modifica i documenti. |
| `--verbose` | Stampa a terminale l'elenco dei link inseriti. |
| `--max-per-term N` | Limite opzionale di link per termine per documento. Il valore predefinito è `0`: nessun limite. |
| `--semantic-threshold X` | Soglia del confronto semantico per le voci di glossario. Il valore predefinito è `0.08`. |

Non esistono opzioni per disattivare il confronto semantico: è sempre attivo.

## Come funziona dentro

Questa parte è per chi vuole capire il meccanismo, ma non è necessaria per usare la skill.

```mermaid
flowchart TD
    A["File .md"] --> B["model.load_doc<br/>titolo, alias, heading, glossario, contesti"]
    B --> C["registry.build_registry<br/>termine → possibili destinazioni"]
    C --> D["masking.mask<br/>zone speciali sostituite da segnaposto"]
    D --> E["scanner.scan<br/>occorrenze, filtri, decisione"]
    E --> F["linker.apply_candidates<br/>inserimento dei link"]
    F --> G["validation.validate<br/>controllo dei link esistenti"]
    G --> V["verification.check_rules<br/>controllo delle regole"]
    V --> H["report.write_report<br/>crosslink-report.md"]
```

| Modulo | Responsabilità |
|---|---|
| `constants.py` | Nomi, elenchi di parole, espressioni regolari. |
| `masking.py` | Protegge le zone che non vanno toccate. |
| `model.py` | Legge un documento e ne estrae titolo, heading, glossario e contesti. |
| `registry.py` | Costruisce il registro dei termini collegabili. |
| `semantic.py` | Confronta i contesti con il coefficiente di Dice. |
| `scanner.py` | Trova le occorrenze e applica i filtri. |
| `linker.py` | Inserisce i link nel testo. |
| `validation.py` | Cerca link rotti e ancore mancanti. |
| `verification.py` | Verifica le regole di linking sul testo finale. |
| `report.py` | Scrive il report leggibile. |
| `cli.py` | Legge i parametri e coordina i moduli. |

### L'ordine dei filtri

Per ogni occorrenza:

1. **Disambiguazione**: se il termine ha più destinazioni, il confronto semantico sceglie quella più affine; se non basta, interviene l'euristica lessicale.
2. **Sezione corrente**: se la destinazione è il titolo della sezione (di qualunque livello) in cui si trova il testo, il link viene scartato.
3. **Voce di glossario che definisce il termine**: se il termine compare nella propria definizione, il link viene scartato.
4. **Controllo semantico del glossario**: se il termine è una voce di glossario scritta in minuscolo e corta (fino a 6 lettere), il contesto della frase deve somigliare alla definizione. Sigle, nomi propri e termini tecnici lunghi si affidano al confronto lessicale.
5. **Link alla pagina stessa**: un titolo di pagina non si linka a se stesso.
6. **Primo per gruppo**: se la sezione di prosa o la singola tabella contengono già un link a quella destinazione, il link viene scartato. La prosa e ogni tabella hanno contatori separati.
7. **Nomi composti**: «Motor» dentro «PASS Motor» non viene linkato, perché è introdotto da una sigla tutta maiuscola; i modificatori in maiuscole miste («Tower Vita», «CDC Data Hub», «Kafka Connect») restano collegabili.
8. **Termini generici**: heading di una sola parola o troppo comuni restano fuori.
9. **Limite opzionale**: solo se richiesto con `--max-per-term`.

Ogni scarto finisce nel report con riga, termine e motivo.

## Il confronto semantico in parole semplici

Si prendono le parole «piene» della frase attorno al termine, si tolgono articoli, preposizioni e parole comuni, e si fa lo stesso con la definizione della destinazione. Poi si misura quante parole hanno in comune.

$$\text{Dice}(A,B) = \frac{2\,|A \cap B|}{|A| + |B|}$$

- 0 significa «nessuna parola in comune».
- 1 significa «stesse parole».

Se il punteggio è sotto la soglia, la frase parla d'altro e il link viene scartato. Il confronto sul contenuto si applica alle voci di glossario scritte in minuscolo e corte, dove il significato conta davvero; per i titoli di sezione e per sigle e nomi propri valgono il confronto lessicale e le regole strutturali viste sopra.

## Idempotenza

Una seconda esecuzione deve inserire **zero** link. Il risultato è garantito da tre meccanismi:

- i link esistenti sono protetti e non vengono ri-scansionati;
- la regola «primo per gruppo» viene inizializzata con i link già presenti;
- il conteggio dei link già presenti alimenta l'eventuale limite opzionale `--max-per-term`.

## Limiti noti

- Il confronto semantico è un'euristica, non un modello linguistico: può sbagliare. Il report dei candidati scartati serve proprio a rivedere i casi dubbi.
- Non c'è lemmatizzazione: «rate» non viene ricondotto a «rata».
- I termini composti da più parole funzionano solo se coincidono con un titolo, un heading o una voce di glossario.
- Una voce di glossario senza `<a id>` non è collegabile.
- Le sigle di due lettere sono escluse: nel testo sono troppo ambigue.
- Non segue i symlink e non esce dalla cartella indicata.
- La skill inserisce link, non li rimuove: un link già presente che viola le regole per sezione resta dov'è.
- Su documenti molto grandi conviene partire da una sottocartella.

## Verifica

Dopo un intervento conviene sempre:

1. leggere il report, in particolare «Candidati scartati» e «Termini ambigui»;
2. controllare che i link rotti siano zero;
3. rieseguire il comando e verificare che inserisca zero link.

## Estendere la skill

- **Nuovo filtro**: aggiungerlo in `scanner.scan`, registrando lo scarto con `skipped.append({...})` e il motivo.
- **Nuova sorgente di contesto**: calcolarla in `model.load_doc` e inserirla in `Doc.contexts`.
- **Nuovo tipo di destinazione**: estendere `Entry` e `build_registry`; la scansione usa solo `path`, `anchor`, `kind` e `label`.
- **Nuovo formato di output**: aggiungere una funzione in `report.py` e richiamarla da `cli.main`.
