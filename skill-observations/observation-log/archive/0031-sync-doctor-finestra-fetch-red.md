---
id: 31
title: "sync-doctor: il check fetch-RED ha un orizzonte che non chiude: la finestra scivola, il rosso resta per sempre"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/sync-doctor"]
siblings_checked: "checked — registro famiglie (skill-families.md): nessuna skill coinvolta (sync-doctor e' tool utente, non skill; istanza-specifica, no propagazione); same-target sibling obs 30 (semantica del filtro RED->nota) escluso: copre il DIRIMENTO fra rosso genuino e falso, non la FINESTRA temporale che mantiene il rosso acceso; obs 24 (check pause senza misura d'eta) escluso: riguarda il check Syncthing, non git-sync; nessuna famiglia di skill pertinente"
area: "finestra temporale del check git-sync fetch-RED in ~/.agents/tools/sync-doctor (righe 154-181)"
date: 2026-12-27
session_context: "run RED=1 delle 15:01:08 (2026-12-27), 5a sessione sulla famiglia git-sync-dns; il RED era gia' auto-risolto al momento della diagnosi"
parked_until:
resolved: 2026-12-27
resolution: "applied: ~/.agents/tools/sync-doctor righe 154-205 — la finestra temporale da sola non dichiara più lo stallo: il fetch/push RED richiede anche la sonda dal vivo (git fetch rc=0 e repo allineato). La sonda è calcolata una volta e riusata dalla riga allineato-a-origin/main. Test: 3 nuovi casi in tools/tests/test_sync_doctor.py (burst con sonda ok = NOTE; burst con sonda rotta = RED; burst con repo indietro = RED); suite 10/10 verde. Verificato sul tool reale: burst iniettato di 33 fallimenti con sonda ok = NOTE, con sonda rotta = RED."
reference: "~/.local/state/git-sync-rs.log (ultimo errore 2026-12-27T13:59:24Z); ~/.local/state/sync-doctor/report.txt"
commands_verified: "run sync-doctor --no-agent --quiet alle 15:03 local -> riga 4 ancora RED con n45=21 a10=1, tutto il resto OK; run replicato il awk del probe con ACTIVE_MIN 10/15/20/30 sul log attuale -> n45=21 a10=1 in tutti i casi (ultimo errore a 13:59:24Z, ancora entro qualunque finestra provata); run tail -400 git-sync-rs.log | awk (finestre 45/10 min, valori del probe) -> n45=21 a10=1, coincide con il report; run git fetch origin main su 6 repo -> rc=0 tutti, 0/0; run curl https://github.com x3 -> http=200, dns 0.008-0.048s; run resolvectl query github.com -> 140.82.121.4 via wlp0s20f3 in 8.2ms; run gitleaks dir .agents -> no leaks found, rc=0; run mem-sync audit -> 182 fatti, coerente, rc=0; run ssh Mac -> 0/0 con origin"
next_actor:
use_evidence: "2026-12-27 applied — fix applicato al tool, suite 10/10, verificato con burst reale"
escalated:
---

**Issue:** Il check fetch-RED di sync-doctor considera "stallo ATTIVO" una finestra temporale, non uno stato: la riga 176 scatta quando `n45 >= STALE_FAILS` e `a10 = 1`, dove `a10` e' un flag che si accende se QUALSIASI comando git fallito ha un timestamp entro ACTIVE_MIN (10 min). Il flag `a10` non si spegne quando i fallimenti cessano: resta legato all'ULTIMO errore mai scritto nel log, e il log di git-sync-rs e' error-only, quindi l'ultimo errore non si cancella e non si marca come "guarito". Consequenza misurata: il 2026-12-27 alle 15:01:08Z il probe ha emesso RED con 21 fallimenti in 45 min, ma alle 15:03 (2 min dopo) la rete era gia' tornata (fetch rc=0 su tutti e 6 i repo, 0/0 con origin, DNS 8.2ms) e il probe ha emesso **RED lo stesso** — il rosso non puo' spegnersi finche l'orizzonte non scivola oltre l'ultimo errore, e allora si spegne da solo, al netto di un guasto che non esiste piu'. Il caso limite peggiore: il probe non ha nessun segnale di "i fallimenti sono cessati", quindi un guasto realmente risolto e uno mai avvenuto sono indistinguibili per la finestra.

**Suggested improvement:** Il filtro temporale dovrebbe essere affiancato da una prova di stato, non sostituito da essa: la riga 176 puo' scattare solo se, oltre a `n45 >= STALE_FAILS` e `a10 = 1`, una sonda DAL VIVO (un `git fetch` reale, gia' presente nella riga 183) fallisce o il repo e' indietro. Il segnale "ultimo errore entro ACTIVE_MIN" dice solo "qualcosa e' fallito di recente", non "sta ancora fallendo"; un `git fetch` dal vivo che torna rc=0 dimostra che il guasto e' finito. In alternativa: distinguere l'errore di trasporto (che si autoripara) dall'errore di stato (commit fallita, unsafe/Merging, gia' separati in cf10/us10) e trattare i primi come NOTE finche' la sonda live non li contraddice. Nota: obs 30 copre il DIRIMENTO rosso-genuino/falso e osserva che la sonda live non serve a distinguere i due (perche' richiede la rete gia' sana); qui il punto e' diverso — la sonda live serve a distinguere il guasto *appena finito* dal guasto *in corso*, ed e' l'unico segnale che lo fa, dato che il log e' error-only e non ha un marker di guarigione.

**Principle:** Un log error-only non ha un segnale di guarigione: l'ultimo errore resta per sempre, quindi qualsiasi orizzonte temporale costruito su di esso misura "quando e' successo l'ultimo errore", non "sta succedendo adesso". Un check che dichiara un guasto in corso deve appoggiarsi a una sonda di stato eseguita adesso, non a una finestra temporale su un log che non registra le guarigioni; altrimenti il verdetto resta acceso per un guasto finito e si spegne da solo con un ritardo arbitrario.
