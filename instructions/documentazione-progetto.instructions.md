---
name: Documentazione obbligatoria del progetto
description: Ogni progetto mantiene un AGENTS.md per l'agente AI e un README.md per l'utente finale. Usare quando si crea un progetto, quando si aggiunge una funzionalità, quando si scrive documentazione o quando AGENTS.md diventa troppo grande e va spezzato in AGENTS-D/.
applyTo: '**'
---

# AGENTS.md e README.md: due documenti, due lettori

Ogni progetto ha in radice **due file**, entrambi mantenuti aggiornati insieme al
codice:

| File | Lettore | Che cosa contiene |
| --- | --- | --- |
| `AGENTS.md` | l'agente AI che lavora al progetto | dettagli tecnici e implementativi, motivati, con schemi |
| `README.md` | chi usa il progetto | come si installa, si avvia e si usa |

Non sono due versioni dello stesso testo: se dicono le stesse cose, uno dei due
è di troppo.

## AGENTS.md

### A che cosa serve

Deve mettere un agente che non conosce il progetto nella condizione di lavorarci
senza indovinare. Nessuna informazione «ovvia», nessun passaggio implicito.
Scrivilo per chi arriva domani e non ha il contesto della conversazione di oggi.

### Contenuti minimi

1. **Che cos'è** il progetto, a chi serve, quali artefatti produce e dove finiscono.
2. **Struttura**: cosa contiene ogni cartella, che cosa è generato e che cosa si scrive a mano, che cosa non va toccato.
3. **Comandi**: installazione, build, test, rilascio. Per ciascuno, il risultato atteso, non solo la riga da digitare.
4. **Scelte tecniche motivate**: non solo che cosa fa il codice, ma perché è fatto così, quali alternative sono state scartate e quali vincoli esterni le impongono (formati, licenze, reti, macchine, tempi, persone).
5. **Regole non negoziabili**: fonti dati ammesse, convenzioni di nome, gestione degli errori, dati sensibili.
6. **Punti aperti e trappole**: che cosa è fragile, che cosa è stato verificato e che cosa no, quali parti non sono state toccate.
7. **Dove sta il resto**: indice di `AGENTS-D/` e rimandi ai documenti di dettaglio.

### Diagrammi

`AGENTS.md` contiene **schemi Mermaid**: struttura e collegamenti devono essere
visibili, non solo descritti. Il testo da solo non permette di ricostruire le
frecce.

- Almeno un **flowchart della pipeline**: chi produce che cosa, in che ordine.
- Almeno un **flowchart o sequence diagram dei flussi**: dati, chiamate, eventi, con le fonti in ingresso e le uscite finali.
- Un diagramma per ogni meccanismo non banale: stati, ereditarietà dei file, cicli di build, propagazione degli errori.
- I diagrammi si aggiornano **insieme al codice**. Un diagramma vecchio è peggio di nessun diagramma, perché induce in errore.

Esempio di granularità attesa (pipeline generica):

```mermaid
flowchart LR
    A["sorgenti/<br/>file in ingresso"] --> B["build<br/>trasformazione"]
    B --> C["data.json<br/>intermedio"]
    C --> D["artefatto 1<br/>vista sintetica"]
    C --> E["artefatto 2<br/>vista di dettaglio"]
    D --> F["rilasci/"]
    E --> F
```

Un diagramma utile dice cose che il codice non dice a colpo d'occhio: confini,
responsabilità, ordine delle operazioni, alternative scartate.

### Quando diventa troppo grande: `AGENTS-D/`

Oltre le ~200 righe, o quando gli argomenti distinti sono più di tre e si perde
la vista d'insieme, si spezza così:

```
AGENTS.md          mappa: obiettivo, struttura, comandi, regole, diagrammi principali, indice
AGENTS-D/
  dati.md          da dove arrivano i dati, formati, regole di calcolo
  interfaccia.md   viste, routing, stato, convenzioni dell'interfaccia
  integrazioni.md  servizi esterni, credenziali, limiti, retry
  ...
```

Regole dello spezzatino:

- `AGENTS.md` resta **autosufficiente per orientarsi**: chi lo legge sa che cosa cerca e dove andarlo a prendere.
- Un file per tema, con un nome che dice l'argomento: niente `altro.md`, `note.md`, `varie.md`.
- Ogni file di `AGENTS-D/` inizia con un riassunto di 3-5 righe e linka i file collegati.
- `AGENTS.md` ha una tabella indice dei file di `AGENTS-D/`, con una riga di descrizione per ciascuno.
- **Un fatto vive in un posto solo**: se un dettaglio sta in `AGENTS-D/`, `AGENTS.md` lo cita, non lo ripete.
- Vale anche per i diagrammi: quello principale in `AGENTS.md`, quelli di dettaglio nel file tematico.

## README.md

### A che cosa serve

È la guida di chi usa il progetto, non di chi lo modifica. Deve bastare per
arrivare al primo risultato senza aprire il codice.

### Contenuti minimi

1. Che problema risolve, in due righe.
2. Requisiti e installazione.
3. Primo uso passo per passo, con un esempio concreto.
4. Comandi o azioni principali, con input e output attesi.
5. Errori comuni e che cosa fare.
6. Dove chiedere aiuto e dove sta la documentazione completa.

### Livello di dettaglio

Si adatta al progetto; un README troppo lungo per un caso semplice è un difetto
quanto uno troppo corto per un caso complesso.

| Progetto | Che cosa mettere nel README |
| --- | --- |
| CLI o libreria | installazione, comandi e API principali, esempi copiabili, exit code |
| servizio o applicazione web | avvio, configurazione, ambienti, percorso utente |
| portale o report | come si apre, che cosa mostra ogni sezione, come si esporta |
| documento o presentazione | struttura, come si rigenera, dipendenze |
| dati o pipeline | sorgenti, come si esegue, dove finiscono gli output |

Nel README non vanno note interne di sviluppo, decisioni di progetto, elenchi di
file o dettagli implementativi: quelli stanno in `AGENTS.md`.

## Verifica prima di considerare finito un lavoro

- [ ] `AGENTS.md` e `README.md` esistono in radice e sono aggiornati.
- [ ] I comandi scritti nei due file funzionano davvero.
- [ ] I diagrammi Mermaid riflettono il codice attuale.
- [ ] Nessuna informazione duplicata fra `AGENTS.md`, `AGENTS-D/` e `README.md`.
- [ ] Il README si capisce senza aprire il codice; l'`AGENTS.md` si capisce senza fare domande.
