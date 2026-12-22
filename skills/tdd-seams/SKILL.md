---
name: tdd-seams
description: Use alongside test-driven-development before writing a test, to choose and declare the public seam under test and keep tests decoupled from internals.
---

# Seam: dove vanno i test

Complemento a `test-driven-development` (skill lockata da `.skill-lock.json`, non modificata): caricala insieme a TDD quando scegli il confine da testare.

Un **seam** è il confine pubblico in cui osservi il comportamento senza guardare dentro: l'interfaccia che il chiamante usa davvero. Scrivi i test ai seam, non contro dettagli privati; preferisci il seam più alto che espone il comportamento richiesto.

Prima di una serie di test, dichiara i seam sotto test e cosa ciascuno copre o non copre. Chiedi conferma solo se il seam non è evidente dal codice o dal contratto: sul lavoro reversibile procedi, presentando il risultato.

I test restano nella cartella `test/` del progetto (singolare), con casi validi e non validi e valori limite.

## Dipendenze

Nessuna: integra `test-driven-development` senza modificarne i file. Fonte dell'inserto: `mattpocock/skills` → `skills/engineering/tdd/SKILL.md` §Seams, adattata all'autonomia del sistema.
