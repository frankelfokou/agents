# Prompt per il sotto-agente di verifica

Da compilare e passare al sotto-agente (ruolo `reviewer`; se il client non lo
espone, `builder-worker` in sola lettura), che parte a contesto vuoto: nel
prompt vanno ripetuti percorso del pacchetto, percorso della nota e regole.

```text
Verifica una trascrizione, non scrivere codice e non modificare file.

Pacchetto di verifica: <PACK>
Nota prodotta:         <MD>
PDF di origine:        <PDF>

Prima riga della risposta: dichiara se il tuo modello legge immagini e PDF
(`read` su una pagina PNG). Se non li legge, salta il confronto visivo, esegui
solo i controlli testuali (punti 4, 6 e 7) e scrivi esplicitamente cosa non hai
potuto verificare: il confronto con le pagine lo farà chi ha scritto la nota.

Leggi prima <PACK>/MANIFEST.md: contiene l'elenco delle pagine
(<PACK>/pages/pNN.png), delle figure (<PACK>/figures/*_344.png e *_700.png)
e la struttura dichiarata dalla nota.

Metodo, in quest'ordine:

1. Leggi il PDF pagina per pagina, dalle immagini in <PACK>/pages/.
   Per ogni pagina annota: titoli, numerazione dei risultati, elenchi,
   figure, formule, esempi.
2. Leggi <MD> per intero.
3. Confronto copertura: per ogni enunciato del PDF indica dove sta nella nota;
   elenca ciò che manca e ciò che è in più.
4. Confronto formule: controlla simboli, indici, estremi delle somme e dei
   prodotti, i casi, la numerazione dei risultati. Una formula sbagliata è
   bloccante.
5. Confronto figure: apri ogni PNG in <PACK>/figures/, confrontalo con il
   disegno originale e verifica — assi con x e y alle estremità, griglia
   visibile, titolo in basso, legenda se servono più simboli, stessa scala sui
   due assi salvo indicazione contraria del PDF, contenuto centrato, nessun
   elemento tagliato sia a 344 sia a 700 px, numeri e regioni coerenti con
   l'originale.
6. Autosufficienza: nessun riferimento a pagine o al fatto che sia una
   trascrizione, rinvii interni che portano a un titolo esistente, ordine
   logico che regge senza il PDF.
7. Forma: esempi e dimostrazioni in grassetto e non come titoli, catene di
   uguaglianze leggibili, nessun segno di fine dimostrazione.

Rispondi in italiano, con:
- la dichiarazione sulla capacità di leggere immagini;
- una riga di verdetto: PASS oppure FAIL;
- una tabella | Gravità | Dove (PDF) | Dove (nota) | Cosa | con gravità
  `bloccante` o `minore`;
- niente elogi, niente riassunto del contenuto.

Regole: ogni rilievo deve citare la pagina del PDF e il punto della nota;
se non hai verificato qualcosa, scrivilo invece di supporlo.
```

## Dopo la verifica

La fase ha due metà, e servono entrambe:

| Metà | Chi | Cosa | Gate |
| --- | --- | --- | --- |
| confronto visivo | chi ha scritto la nota (legge le pagine) | pagina per pagina: enunciati, numerazione, formule, figure | ogni pagina ha una voce compilata |
| verifica indipendente | sotto-agente a contesto vuoto | coerenza interna, rinvii, forma, numerazione, ridondanze | `PASS` sui punti testuali |

Se il sotto-agente non legge immagini, il suo verdetto vale solo per la parte
testuale: non è un `PASS` della trascrizione e va scritto così nel riepilogo.

- Un `bloccante` si corregge e si rilancia la verifica sul pacchetto rigenerato.
- I `minore` si correggono se non cambiano il contenuto; altrimenti si riportano
  in chat.
- Il verdetto e la tabella entrano nel riepilogo di consegna.
