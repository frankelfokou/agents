---
id: 30
title: "sync-doctor: la sonda d' non distingue il rosso genuino dal falso, e l'opzione a noleggiarla come se lo facesse"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/sync-doctor"]
siblings_checked: "checked — registro famiglie (skill-families.md): nessuna skill coinvolta (sync-doctor e' tool utente, non skill; istanza-specifica, no propagazione); same-target sibling obs 22 (recidiva non portata al prompt) e obs 24 (check pause senza misura d'eta) esclusi: coprono difetti del CHECK (visibilita' della recidiva, eta' della pausa), non la SEMANTICA del filtro RED->nota; nessuna famiglia di skill pertinente"
area: "semantica del check fetch-RED di sync-doctor e valutazione delle opzioni a-d della famiglia DNS"
date: 2026-12-27
session_context: "run RED=1 delle 03:22:06 (2026-12-27), 4a sessione sulla famiglia git-sync-dns, protocollo avversario 4/4 TRIGGERED"
parked_until:
resolved: 2026-12-28
resolution: "Routed from ~/.agents/tools/sync-doctor to ~/.local/state/sync-doctor/ESCALATION.md: sync-doctor non contiene la raccomandazione a-d/d'. Already applied by the 2026-12-27 session: ESCALATION.md Aggiunta 2026-12-27 specifica il limite di d' (sonda rc=0 solo su falsi positivi, fallisce sui rossi genuini), separa i costi di a (rimuove l'accoppiamento resolver==gateway) e d' (non avrebbe risparmiato la sessione del 27/12) e lo scrive nella raccomandazione a+d'. Nessun edit staged (weekly review 2026-12-28) | [review Linux 2026-12-28] routed from ~/.agents/tools/sync-doctor to ~/.local/state/sync-doctor/ESCALATION.md (il tool non contiene la specifica d'); applied, staged patch at skill-updates/2026-12-28/_target-files/ESCALATION.md.patch (weekly review; il fallback DNS pubblico e' l'opzione b nella tabella 26/12, non a)"
reference: "~/.local/state/sync-doctor/adversarial-20261227/FACTS.md §10 (prova contro-fattuale) e PLAN-FINAL.md (contro-correzione su d')"
commands_verified: "run adversarial-plan note git-sync-dns -> triggered=true count=4/3 (protocollo avversario obbligatorio); run grep 'Could not resolve host' sul log -> ultimo fetch fallito 02:26:02Z, check alle 02:22:06Z -> il resolver era ANCORA DOWN al check; run grep -c 'failed to push some refs' -> 40 righe push REJECTED, 1 nella finestra (chezmoi 01:50:50Z); run git fetch origin main x5 -> rc=0, tutti 0/0; run sync-doctor --no-agent --quiet alle 02:38:33Z -> riga 4 NOTE (a10=0), non RED"
next_actor:
use_evidence:
escalated:
---

**Issue:** La proposta d' (ESCALATION.md, 20/12, mai applicata) e' stata trattata per due run come il filtro che avrebbe risparmiato le sessioni LLM della famiglia DNS. La prova contro-fattuale del 2026-12-27 mostra che d' **non distingue un rosso genuino da un falso**: la sua condizione e' «sonda fresca (1 git fetch dal vivo per repo) con rc=0 e allineata -> nota invece del RED», cioè richiede che la rete gia' funzioni. In un burst DNS reale, alle 02:22:06Z il resolver era ancora down (ultimo fetch fallito 02:26:02Z): la sonda sarebbe fallita su tutti e 5 i repo, il rosso resterebbe, e la sessione verrebbe spesa. d' filtra i falsi positivi, non i veri; il 27/12 il rosso era vero (31 eventi fetch falliti, 93 righe ERROR, 5 repo, per 35 min) e la non-riparazione era comunque l'esito corretto. Ne segue che la decisione «a+d'» della raccomandazione, se letta come «d' mi risparmia le sessioni», e' sbagliata: il risparmio lo porta **a** (DNS pubblico sul servizio), che spezza l'accoppiamento resolver==gateway scoperto lo stesso giorno.

**Suggested improvement:** Nell'ESCALATION.md, alla voce d', specificare il *limite* di validita' accanto alla specifica: d' e' valida solo quando la sonda fresca torna rc=0 (resolver gia' risolto), cio' per i falsi positivi; sui rossi genuini il check deve restare rosso e la diagnosi costa inevitabilmente una sessione. Separare quindi i due costi nella raccomandazione: «a» riduce i burst (e quindi i rossi genuini futuri), «d'» riduce le sessioni sui rossi falsi residui. Se il proprietario sceglie a+d', il risparmio atteso viene dalla sola a, e va detto per iscritto perche' l'opzione d' non viene percepita come gratuita.

**Principle:** Un filtro che usa come segnale lo stato che si vuole verificare non distingue il guasto dal rumore: la sonda «la rete funziona?» è vera esattamente quando il guasto non c'è, quindi fallisce proprio nel caso in cui il rosso è corretto. Prima di promuovere un filtro come risparmio, chiedere quale delle due situazioni discriminate copre davvero, e scrivere il limite accanto alla specifica invece che lasciarlo implicito.
