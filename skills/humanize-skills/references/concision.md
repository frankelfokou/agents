# Concision — craft rules (on-demand, it/en)

**Load trigger:** quando una riscrittura deve *rafforzare* la prosa, non solo
togliere i pattern AI — dopo il pass di superficie, o su richiesta esplicita di
testo più asciutto/forte. Mai a startup.

**Provenienza:** derivato da Strunk, *The Elements of Style* (1918, pubblico
dominio), regole di composizione 10, 11, 12, 16, 18. La regola 13 (omit
needless words) e la 15 (parallel construction) sono già in `core-rules.md`
(§5.1, §2.1) e non si ripetono. Le regole d'uso (virgole, 1-7) e il glossario
delle parole abusate sono specifiche dell'inglese: escluse, quel territorio è
dei file lingua.

**Precedenza:** questo file non scavalca mai il no-edit gate, il fact-lock o il
file lingua — è un layer di mestiere che corre dopo. La concisione non è
compressione: se una frase perde l'unico hedge che un'incertezza reale
richiedeva, va rimesso (vince il fact-lock).

---

## 1. Voce attiva · Active voice (Strunk 10)

EN: "The report was written by the team." → "The team wrote the report."
IT: "Il report è stato scritto dal team." → "Il team ha scritto il report."

Il passivo si tiene solo quando l'attore è ignoto o irrilevante:
"il server è stato riavviato alle 03:00" resta.

## 2. Forma positiva · Positive form (Strunk 11)

EN: "He was not often on time." → "He usually came late."
IT: "Non è quasi mai puntuale." → "Di solito arriva in ritardo."

Il "non" si tiene per la negazione vera e per l'antitesi: "non un errore di
dati, ma di schema".

## 3. Definito, specifico, concreto · Definite, specific, concrete (Strunk 12)

EN: "A period of unfavorable weather set in." → "It rained every day for a week."
IT: "Si è verificata una condizione meteo avversa." → "Ha piovuto ogni giorno per una settimana."

Mai scambiare uno specifico reale con una frase "più pulita" ma più vaga: i
numeri e i fatti appartengono al fact-lock, non alla levigatezza.

## 4. Parole vicine · Keep related words together (Strunk 16)

EN: "The system, after completing synchronization with the remote server and verifying every checksum, restarts." → "After synchronizing and verifying every checksum, the system restarts."
IT: "Il sistema, dopo aver completato la sincronizzazione con il server remoto e verificato tutti i checksum, si riavvia." → "Dopo la sincronizzazione e la verifica dei checksum, il sistema si riavvia."

Soggetto e verbo non si separano con incisi lunghi: l'inciso va prima o dopo,
mai in mezzo.

## 5. Parola enfatica a fine frase · Emphatic words at the end (Strunk 18)

EN: "We finally finished the migration, after three failed attempts." → "After three failed attempts, we finally finished the migration."
IT: "Abbiamo completato la migrazione, dopo tre tentativi falliti." → "Dopo tre tentativi falliti, abbiamo completato la migrazione."

La notizia chiude la frase. In italiano l'effetto arriva dall'ordine tema →
rema: si costruisce così, non si forza l'inglese.

---

**Self-check:** il change-magnitude di SKILL.md si applica anche qui; dopo
questo layer lo stima di nuovo e lo dichiara. Un testo già asciutto non va
"conciso" per zelo: vale il no-edit gate.

<!-- adattamento locale (2026-12-11): file nuovo, derivato da Strunk 1918
     (pubblico dominio). Se la skill viene aggiornata da fonte esterna, questo
     file sopravvive ma il puntatore nell'indice di SKILL.md va riapplicato —
     vedi il marcatore di adattamento in fondo a SKILL.md. -->
