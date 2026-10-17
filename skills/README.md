# Skills

Competenze riutilizzabili dagli agenti. Una sottocartella per skill, ciascuna con un
file `SKILL.md`.

## Formato di SKILL.md

```markdown
---
name: nome-skill
description: Quando usare questa skill e cosa fa.
---

# Titolo

Istruzioni operative, passi, esempi e criteri di verifica.
```

## Regole

- La `description` deve spiegare **quando** la skill va caricata, non solo cosa fa.
- Le istruzioni devono essere verificabili e non ambigue.
- Una skill deve restare autonoma: non dipendere da altre skill non dichiarate.

## Ricerca preventiva su GitHub

Prima di **creare** o **valutare** una skill, cercare su GitHub se ne esiste già una
simile e affidabile.

1. Cercare repository e file `SKILL.md` pertinenti all'argomento.
2. Valutare l'affidabilità: manutenzione recente, numero di stelle, autore riconoscibile,
   istruzioni verificabili, assenza di dipendenze inutili.
3. Se esiste una skill affidabile, **usarla come punto di partenza** per la nuova skill,
   adattandola al contesto del progetto.
4. Se non esiste nulla di adatto, procedere da zero.
5. Citare nel `SKILL.md` la fonte di ispirazione, se la skill deriva da una esistente.

Non copiare ciecamente: verificare che le istruzioni siano corrette e adatte al
contesto prima di adottarle.

## Dipendenze

Se una skill richiede strumenti, librerie o pacchetti non presenti nell'ambiente:

1. **Non installare nulla in autonomia.**
2. Verificare prima se esiste un'alternativa senza dipendenze (es. libreria standard).
3. Se la dipendenza è necessaria, **chiedere il permesso all'utente** prima di installarla,
   indicando: nome del pacchetto, comando di installazione e motivo.
4. Se l'utente nega il permesso, usare l'alternativa disponibile oppure segnalare
   che l'operazione non è eseguibile.

Ogni skill che ha dipendenze deve dichiararle in una sezione **Dipendenze** del proprio
`SKILL.md`, con il comando di installazione per i sistemi supportati.
