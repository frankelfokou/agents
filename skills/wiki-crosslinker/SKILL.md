---
name: wiki-crosslinker
description: 'Inserisce link incrociati tra i file Markdown di una wiki, sia dentro lo stesso file sia tra file della stessa cartella. Usare quando si chiede di collegare o cross-referenziare documenti, trasformare titoli e sezioni in link, creare una rete di rimandi tra appunti, verificare i link rotti di una cartella di .md, o produrre un report dei link inseriti. Genera sempre un report con i candidati scartati.'
---
# Wiki Crosslinker

Costruisce un registro dei titoli, degli alias e delle sezioni di una wiki Markdown, poi trasforma in link le occorrenze di quei termini nel testo. Ogni intervento è tracciato in `crosslink-report.md`, che riporta anche la verifica delle regole; non viene creato alcun file di diff.

Il livello **lessicale** e quello **semantico** lavorano sempre insieme: il primo trova le occorrenze, il secondo sceglie il target giusto e verifica le voci di glossario. Non esiste una modalità solo lessicale.

Il dettaglio dell'implementazione (architettura dei moduli, algoritmo semantico, formato del report) è in `README.md`, nella stessa cartella.

## Quando usarla

- Chiedi di collegare fra loro i documenti di una cartella (o un singolo file).
- Vuoi un indice di rimandi a partire dai titoli già presenti.
- Devi controllare se una wiki ha link rotti o ancore inesistenti.
- Vuoi un report di che cosa è stato linkato e di che cosa è stato scartato.

Non serve per: riscrivere il testo, riassumere, tradurre, generare contenuti nuovi.

## Dipendenze

Nessuna. Solo libreria standard di Python 3.8 o superiore (`pathlib`, `re`, `argparse`). Non installare pacchetti.

## Procedura

1. Individua il target: un file `.md` oppure una cartella (scansione ricorsiva).
2. Esegui prima in simulazione, poi per davvero:

```bash
python3 ./scripts/crosslink.py <file-o-cartella> --dry-run --verbose
python3 ./scripts/crosslink.py <file-o-cartella>
```

3. Leggi `crosslink-report.md`: se nella tabella dei link rotti compaiono `TARGET_MISSING` o `ANCHOR_MISSING`, correggi il documento o segnala. Se nella sezione «Violazioni delle regole» compaiono righe, correggi il documento o segnala.
4. Esegui una seconda volta: deve inserire **zero** link (idempotenza).
5. Non viene prodotto alcun file di diff: se la cartella non è sotto controllo di versione, la simulazione è l'unico modo per vedere in anticipo le modifiche.

## Che cosa viene linkato


| Elemento                                      | Diventa un link                           | Note                                                                                                           |
| ----------------------------------------------- | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Titolo di pagina                              | sì, verso il file                        | anche gli `aliases` del frontmatter                                                                            |
| Heading di sezione                            | sì, verso `file.md#anchor`               | grassetto e numerazione vengono tolti per il confronto; un `<a id="...">` esplicito ha la precedenza           |
| Voce di glossario con `<a id>`                | sì, verso `#anchor`                      | la voce è il termine in grassetto nella riga di tabella che segue l'ancora; sotto i 3 caratteri viene esclusa |
| Heading di una sola parola, corto o comune    | no                                        | confidenza media, finisce nel report                                                                           |
| Titolo che inizia con articolo o preposizione | no                                        | eviterebbe link come «il DB disaccoppiato»                                                                   |
| Parola dentro un nome composto                | no                                        | solo se introdotta da una sigla tutta maiuscola («PASS Motor»); «Tower Vita», «CDC Data Hub» e «Kafka Connect» restano collegabili |
| Termine presente in più documenti            | solo se il confronto semantico lo risolve | altrimenti resta ambiguo e viene segnalato                                                                     |
| Seconda occorrenza nello stesso gruppo        | no                                        | un solo link per target per sezione di prosa e per tabella: vale la prima occorrenza                          |
| Link in una tabella già presente nella prosa  | sì                                        | le tabelle hanno un contatore separato, come sezioni a sé                                                     |
| Titolo della sezione in cui si trova il testo | no                                        | il testo non rimanda all'heading che lo contiene                                                               |
| Cella di tabella dalla seconda colonna       | sì                                        | la prima colonna resta protetta                                                                                |
| Termine nella propria definizione di glossario | no                                      | evita l'autolink dentro la riga che definisce il termine                                                       |
| Ripetizioni nel documento                     | sì, una per sezione (di qualunque livello) e una per tabella | non c'è nessun tetto per termine                                                     |
| Riferimento alla propria pagina               | no                                        | si linkano solo le proprie sezioni, con `#anchor`                                                              |

## Zone che non vengono mai toccate

- Frontmatter YAML.
- Blocchi di codice (``` e ~~~) e codice inline.
- Link e immagini già presenti.
- Righe di heading.
- Didascalie delle figure e righe interamente in corsivo.
- Tag HTML, URL e indirizzi email.
- Prima colonna delle tabelle: le colonne dalla seconda in poi possono contenere link.
- Citazioni (`>`), blocchi HTML e blocchi matematici (`$$`).

Il testo normale, gli elenchi, le parti inline (grassetto, corsivo) e le colonne di tabella dalla seconda in poi possono contenere link.

Per sezione si intende l'intervallo fra un header e il successivo, di qualunque livello (h2, h3, ...): anche una sotto-sezione è una sezione a sé, con il proprio contatore. Un link nella sezione padre non impedisce lo stesso link nella sotto-sezione.

Le tabelle hanno un contatore di ripetizioni proprio, come se fossero sezioni a sé: un link nella prosa della sezione non impedisce lo stesso link in una tabella, e ogni tabella conta separatamente. Dentro una tabella vale la prima occorrenza per destinazione, sempre dalla seconda colonna in poi.

## Verifica delle regole

Alla fine dell'esecuzione la skill ricontrolla il testo e scrive nel report la sezione `Violazioni delle regole`. In simulazione controlla il testo attuale; in scrittura il testo appena salvato.

Le regole verificate sono:

- nessun link nella prima colonna di una tabella;
- nessun link al titolo della sezione che lo contiene;
- un solo link per destinazione nella stessa sezione di prosa o nella stessa tabella;
- nessun link alla voce di glossario che definisce il termine;
- nessun link dentro un titolo.

Una violazione non blocca l'esecuzione: viene elencata con file, riga, regola e dettaglio, così può essere corretta a mano. Le stringhe che sembrano link ma stanno dentro codice, frontmatter, HTML, matematica, didascalie o citazioni non sono considerate link e non vengono segnalate.

## Output

- `crosslink-report.md` — riepilogo, link inseriti, candidati scartati con il motivo, link rotti, violazioni delle regole, termini ambigui non risolti.
- Il file è escluso dalla scansione, altrimenti il report linkerebbe se stesso e crescerebbe a ogni esecuzione.
- Nessun changelog o file diff viene creato.

## Comandi utili

```bash
python3 ./scripts/crosslink.py .                      # tutta la wiki
python3 ./scripts/crosslink.py note.md                # un solo file
python3 ./scripts/crosslink.py docs --dry-run         # simulazione
python3 ./scripts/crosslink.py docs --verbose         # elenco dei link inseriti
python3 ./scripts/crosslink.py docs --max-per-term 3  # limite opzionale per termine
python3 ./scripts/crosslink.py docs --semantic-threshold 0.15
```

Il limite di link per termine è **disattivato** per impostazione predefinita (`--max-per-term 0`). L'unica regola sulle ripetizioni è quella per gruppo: se lo stesso target compare più volte nella stessa sezione di prosa o nella stessa tabella, si linka solo la prima occorrenza. Ogni header, di qualunque livello, apre una nuova sezione.

## Limiti noti

- Il confronto semantico è sempre attivo, ma resta un'euristica: non è un modello linguistico. La tabella dei candidati scartati serve a rivedere i casi dubbi.
- Il controllo semantico sul contenuto si applica alle voci di glossario scritte in minuscolo e corte, dove il significato della frase conta davvero; per i titoli di sezione e per sigle e nomi propri valgono il confronto lessicale e le regole strutturali (sezione corrente, prima occorrenza).
- Non c'è lemmatizzazione: «rate» non viene ricondotto a «rata». I termini devono comparire nella forma registrata.
- I termini composti da più parole funzionano solo se coincidono con un titolo, un heading o una voce di glossario.
- Una voce di glossario senza `<a id>` non è collegabile: le ancore vanno aggiunte prima di eseguire la skill.
- Le sigle di due lettere (AR, AS, CC, UP) sono escluse: nel testo sono troppo ambigue per un rimando automatico.
- Non segue i symlink e non esce dalla cartella indicata.
- Le ancore sono calcolate in stile GitHub; se il documento usa `<a id>` espliciti, quelli hanno la precedenza. Un `<a id>` collocato lontano dal titolo a cui si riferisce viene attribuito al titolo successivo: è un errore del documento, non dello script.
- Su documenti molto grandi conviene partire da una sottocartella.

## Strato semantico

Il link non è mai solo lessicale. Per ogni occorrenza:

1. Il registro lessicale propone tutte le occorrenze del termine (richiamo).
2. Il confronto semantico misura la sovrapposizione tra il contesto dell'occorrenza (finestra di ±10 parole) e il contesto del target: il testo che segue un heading oppure la definizione della voce nel glossario.
3. Il confronto usa il coefficiente di Dice sulle parole piene (niente stopword, numeri o articoli): due insiemi identici valgono 1, due insiemi senza parole in comune valgono 0.
4. Se il termine è ambiguo (più target), vince il target con il contesto più affine; se il confronto non basta, si usa l'euristica lessicale e, se neanche quella risolve, il termine resta ambiguo nel report.
5. Per le voci di glossario scritte in minuscolo e corte (fino a 6 lettere), se il punteggio è sotto `--semantic-threshold` (default 0.08) il link viene scartato e annotato come «semantic mismatch». Sigle, nomi propri e termini tecnici lunghi si affidano al confronto lessicale.

È lo stesso principio dell'algoritmo di Lesk per la disambiguazione dei significati, adattato ai link di una wiki. Resta in libreria standard, senza dipendenze.
