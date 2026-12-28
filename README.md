# ~/.agents

Fonte unica, versionata su GitHub, degli elementi **cross-agent** delle mie macchine: skill, memoria globale e gli strumenti che la sincronizzano.

## Struttura

```
~/.agents/
├── README.md            # questo file
├── SKILLS.md            # convenzioni, fonti, adattamenti, dipendenze
├── validate-skill.py    # verifica il formato delle skill
├── .gitattributes       # merge=union su memory/MEMORY.md
├── memory/              # memoria globale dell'agente (L1 in git, L2 locale)
│   ├── MEMORY.md        # L1: fatti stabili, iniettata nel prompt
│   ├── global.db        # L2: SQLite/FTS5, locale, ignorata da git
│   └── global.<host>.ndjson   # specchio L2 della macchina, in git
├── tools/
│   ├── mem-sync         # esporta/importa lo specchio L2 e fonde
│   ├── opencode-cred-guard  # compatta le credenziali opencode multi-linea
│   ├── worker-partitions    # gate deterministico di indipendenza dei contesti worker
│   ├── karabiner-keyboards-sync  # tiene valide le impostazioni Karabiner per ogni tastiera
│   ├── sync-doctor                  # guardiano orario della sincronizzazione fra macchine
│   ├── pending-session              # apre una sessione «Unread» per decisioni umane
│   ├── tests/test_mem_sync.py        # test esaustivi della fusione
│   ├── tests/test_karabiner_keyboards_sync.py  # test del sync tastiere Karabiner
│   ├── tests/test_worker_partitions.py  # test del gate worker
│   ├── tests/test_sync_doctor.py     # 16 casi: verdetto RED, prova dal vivo, modello flash, escalation
│   └── tests/test_pending_session.py # 4 casi: Unread per escalation e per decisioni parked
└── skills/
    └── <id>/
        └── SKILL.md
```

`skills/` contiene **solo cartelle di skill**. Niente README, script o file di servizio: opencode registrerebbe `skills/README.md` come skill `README`.

`memory/` è lo scope **globale** del server MCP `memory`: `MEMORY.md` è il livello L1 (poche righe, sempre nel prompt, condivise tra le macchine via git), `global.db` è il livello L2 (archivio cercabile, locale alla macchina). La memoria di **progetto** vive invece in `<progetto>/.agents/memory/` e nasce con `opencode-memory-server init --project` o alla prima scrittura, se il progetto contiene `.agents/` o `openspec/`.

## Memoria fra le macchine

Sono due livelli con due meccanismi diversi, e conviene non confonderli.

**L1 — un file unico condiviso.** `memory/MEMORY.md` è lo stesso file su tutte le macchine. `.gitattributes` gli applica `merge=union`: la L1 è una lista di righe indipendenti con il marker `<!-- mem:<uid> -->`, quindi due macchine che promuovono nello stesso momento sommano le righe invece di andare in conflitto. `union` agisce solo sugli hunk in conflitto: una cancellazione fatta da un lato passa, ma se due scritture toccano righe adiacenti il risultato tiene entrambe (nessuna riga persa, al massimo un doppione visibile).

**L2 — un DB per macchina, uno specchio per macchina.** Il DB SQLite resta locale; ogni macchina esporta il **proprio** specchio `memory/global.<host>.ndjson` e importa tutti i `global*.ndjson` presenti in `origin/main`. Due scrittori su percorsi diversi non possono entrare in conflitto.

La fusione, in `tools/mem-sync`, ha queste regole:

| Caso                                 | Esito                                                                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| Fatti con `updated_at` diverso       | vince il più recente                                                                                                     |
| Pari `updated_at`, contenuto diverso | vince la chiave maggiore di `(hash, body)`: **lo stesso lato su ogni macchina**, indipendentemente dall'ordine di import |
| Cancellazione soft (`deleted_at`)    | propaga e vince se è più recente                                                                                         |
| Cancellazione hard (`DELETE`)        | **non** propaga: il fatto rinasce dal lato che lo ha ancora. Usare il soft delete                                        |
| Link                                 | insieme che cresce: l'unione non perde nulla, ma un link rimosso da un lato torna                                        |
| Riga malformata                      | scartata, la sync continua                                                                                               |

Un solo processo fa git: **`git-sync-rs`** (commit, fetch, rebase, push). `mem-sync` legge `origin/main` in sola lettura e scrive solo il proprio file: nessun `fetch`, `commit`, `pull` o `push`. Il lock è in `$TMPDIR`, mai nel repo.

## Cosa è cross-compatibile

| Elemento | Percorso               | Chi lo legge                                                                                   |
| -------- | ---------------------- | ---------------------------------------------------------------------------------------------- |
| Skill    | `skills/<id>/SKILL.md` | opencode, Codex e Cursor da `~/.agents/skills/`; Claude Code e Copilot da una cartella propria |

Lo standard è [Agent Skills](https://agentskills.io/specification): frontmatter con `name` (kebab-case, uguale al nome della cartella) e `description` che spiega **quando** usare la skill.

Claude Code e Copilot non leggono `~/.agents/skills`. Se servono anche lì, un symlink per skill:

```bash
mkdir -p "$HOME/.claude/skills" "$HOME/.copilot/skills"
for d in ~/.agents/skills/*/; do
  ln -sfn "$d" "$HOME/.claude/skills/$(basename "$d")"
  ln -sfn "$d" "$HOME/.copilot/skills/$(basename "$d")"
done
```

## Nuova macchina

```bash
git clone git@github.com:frankelfokou/agents.git ~/.agents
python3 ~/.agents/validate-skill.py
```

Nessun altro passaggio: `~/.agents/skills/` è già un percorso di scoperta globale di opencode, Codex e Cursor.

## Skill dentro un progetto (opzionale)

Le skill globali sono già disponibili senza symlink. Se un progetto deve
versionare le proprie skill sotto `.agents/skills/`, crea `.agents/` come
directory reale e linka le singole skill:

```bash
mkdir -p .agents/skills
ln -s ~/.agents/skills/<id> .agents/skills/<id>
```

**Non** symlinkare l'intera directory (`.agents -> ~/.agents`): renderebbe
`.agents/memory/` uguale alla memoria globale. Il server `memory` rifiuta di
inizializzare la memoria di progetto su un `.agents` symlinkato.

## Verifica

```bash
python3 validate-skill.py
python3 tools/tests/test_mem_sync.py -v                 # 37 test: fusione L2, audit, merge union della L1
python3 tools/tests/test_worker_partitions.py -v        # 20 test: gate di indipendenza dei worker
python3 tools/tests/test_karabiner_keyboards_sync.py -v # 21 test: sync tastiere Karabiner (guardia piattaforma inclusa)
~/.agents/tools/mem-sync audit                          # coerenza DB <-> specchi <-> L1, exit 1 se rotta
```

`worker-partitions` ha la sua sezione qui sotto. `validate-skill.py` controlla `SKILL.md`, frontmatter, coerenza `name`/cartella, link relativi e path di altre macchine.

`mem-sync audit` è il controllo di integrità delle due memorie. Esce `1` se trova **problemi**: fatto presente in uno specchio ma assente dal DB, marker `mem:<uid>` della L1 senza fatto o duplicato, divergenza di contenuto con lo stesso `updated_at` fra DB e `origin/main`. Gli **avvisi** (fatto da esportare o da importare, link che punta a un fatto assente) non fanno fallire il comando; `--strict` li promuove a problemi. `--storia` aggiunge la scansione di tutti gli specchi passati in git per trovare fatti spariti: legge i blob in un solo `git cat-file --batch`, quindi costa meno di un secondo anche con migliaia di commit. Se `mem-sync` è in esecuzione l'audit gira lo stesso, in sola lettura.

Gira da solo una volta a settimana: `mem-sync-audit.timer` (systemd utente, lunedì 09:15 ± 15 minuti) e `com.user.mem-sync-audit` (launchd sul Mac, lunedì 09:15). Entrambi eseguono `tools/mem-sync-audit --storia`, che scrive in `~/.local/state/mem-sync-audit.log` (Mac: `~/Library/Logs/mem-sync-audit.out`) e manda una notifica **solo** se l'audit esce diverso da 0.

`test_mem_sync.py` non tocca i dati veri: crea sandbox in directory temporanee con una copia di `tools/mem-sync` e lo schema copiato dal DB reale in sola lettura. Copre roundtrip, precedenze, commutatività (ordine di import irrilevante), cancellazioni, link, righe rotte, lettura di tutti gli specchi, l'audit (problemi e avvisi, `--strict`, `--storia`) e l'intero comportamento di `merge=union` (compreso un controllo negativo senza l'attributo).

## Gate dei worker (worker-partitions)

`tools/worker-partitions` decide con regole fisse se `builder` può lanciare `builder-worker` in parallelo. Un contesto dipendente richiederebbe un agente che allinei i risultati; il worker nasce e muore con un contesto chiuso il cui output si usa com'è, quindi l'indipendenza va provata prima dello spawn, non sperata.

Il gate è in due tempi: `check` prima di lanciare i worker, `verify` sui file cambiati dopo.

| Comando                                                                     | Cosa fa                                                                                         | Exit                                              |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| `worker-partitions check <manifest.tsv> [--root DIR]`                       | risolve i pattern, cerca file condivisi, pattern sovrapposti e riferimenti statici fra contesti | `0` indipendenti; `1` conflitto; `2` manifest/uso |
| `worker-partitions verify <manifest.tsv> --changed [FILE ...] [--root DIR]` | ogni path cambiato (argomenti o stdin) deve stare in una sola partizione                        | `0` ok; `1` fuori partizione o conteso            |

Il manifest sono righe `<contesto>\t<pattern>[\t<comando test>]`: commenti `#` e righe vuote ignorati, un contesto può comparire su più righe. Il contesto `builder` elenca i file che il padre scrive mentre i worker lavorano, così anche il padre entra nel controllo. I pattern sono relativi alla radice, con `*`, `?`, `[...]` e `**`; `src/a/**` copre `src/a` e tutto sotto.

Cosa conta come conflitto in `check`:

| Controllo           | Esempio                                                                                                                                               |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| file condiviso      | `C1` e `C2` risolvono entrambi `src/a/x.py`                                                                                                           |
| pattern sovrapposti | `src/**` contro `src/b/**`                                                                                                                            |
| dipendenza statica  | `C1` importa `C2`: Python `from`/`import` (relativi e assoluti per suffisso), JS/TS relativi, `source` shell, `#include`, import Go, `mod`/`use` Rust |
| menzione letterale  | un doc o un config di `C1` cita il path di un file di `C2`                                                                                            |
| pattern vuoto       | il glob non risolve nessun file: errore `2`, non un contesto vuoto                                                                                    |

La lista dei file viene da `git ls-files -co --exclude-standard` quando la radice è la radice di un repo git; altrimenti `os.walk` saltando `.git`, `node_modules`, `__pycache__`, `.venv`.

Regole d'uso in `builder` (profilo agente, `~/.config/opencode/agents/builder.md`): manifest + `check` prima di lanciare, un worker per partizione nello stesso messaggio; `verify` deve uscire `0` perché i risultati si usino come sono. Due esclusioni valgono anche col gate verde: partizione con path costruiti a runtime (`getenv`/`environ`, concatenazione di path) o con file generati condivisi → implementa il builder in serie. Se `verify` esce diverso da `0`, quella partizione non ritenta in parallelo. Per T3+ il manifest lo scrive `planner` in `partitions.tsv` accanto a `PLAN.md`; per T1-T2 lo scrive il builder.

**Limite dichiarato**: `check` è statico e fallisce chiuso su ciò che legge. Non vede un accoppiamento che esiste solo a runtime (path costruito da una stringa, variabile d'ambiente, riga di DB): in quel caso può dire `0` e l'accoppiamento emerge solo da `verify`, cioè a danno avvenuto. Un worker, per giunta, gira con la shell dell'host: può scrivere fuori dal suo contesto per path assoluto.

**Soluzione più forte valutata e rinviata**: un `git worktree` per partizione con applicazione dei patch verificata sui path. Chiude il buco (la collisione diventa impossibile nell'albero reale) ma costa due comandi nuovi, quattro passi di flusso, pulizia dei worktree e quattro classi di test, per un episodio mai osservato (`n=0`). Si costruisce se scatta uno dei trigger: `verify` esce 1 in un run reale; run paralleli ≥2 a settimana per un mese; un progetto con ≥10 file per partizione.

20 test: `python3 tools/tests/test_worker_partitions.py -v` (sandbox in `/tmp/opencode`; copre manifest, indipendenza, conflitti, contesto `builder`, `verify` da argomenti e da stdin).

## Tastiere Karabiner (karabiner-keyboards-sync)

Karabiner-Elements ignora i dispositivi che si presentano come tastiera **e** pointing device se hanno identità Apple (`device_utility.hpp`: `is_pointing_device && is_apple && !ignore_configured`), e ignora di default anche tastiere che dichiarano consumer o game pad (`profile.hpp`: `make_device_ignore_default_value`). L'override vive solo nella voce esatta di `profiles[].devices` (`device_identifiers::operator==`, nessuna wildcard), quindi una configurazione statica non copre tastiere future.

`tools/karabiner-keyboards-sync` chiude il buco a runtime: ogni giro legge `karabiner_cli --list-connected-devices` e aggiunge al profilo selezionato di `~/.config/karabiner/karabiner.json` la voce `{"identifiers": ..., "ignore": false, "manipulate_caps_lock_led": true}` per ogni tastiera non virtuale che dichiara pointing device, consumer o game pad. Le voci proprie si tolgono alla disconnessione (stato in `~/.local/state/karabiner-keyboards-sync/state.json`); quelle modificate a mano restano.

| Macchina | Scheduler                                              | Cadenza | Log                                           |
| -------- | ------------------------------------------------------ | ------- | --------------------------------------------- |
| macOS    | `com.user.karabiner-keyboards-sync` (launchd, chezmoi) | 10 s    | `~/Library/Logs/karabiner-keyboards-sync.out` |

Solo macOS: Karabiner-Elements esiste solo lì. Su Linux lo strumento esce subito con 0 (`sys.platform != "darwin"`, niente letture né scritture), il plist non viene applicato perché `.chezmoiignore` ignora `Library/**`, lo script `run_onchange` è un `exit 0` e nessuno scheduler lo invoca. Lo strumento e questa documentazione vivono in `~/.agents` e restano condivisi su entrambe le macchine via git.

Karabiner ricarica il file da solo e acquisisce il dispositivo; niente riavvii. Verifica: `python3 tools/tests/test_karabiner_keyboards_sync.py -v` (21 test), oppure `tools/karabiner-keyboards-sync --dry-run`.

## Guardia credenziali opencode

`tools/opencode-cred-guard` esiste per un guasto di OpenCode 2.4.5: la tabella `credential` di `~/.local/share/opencode/opencode.db` deve contenere `value` come JSON **su una riga**. Un valore indentato manda in 500 `/api/model`, `/api/provider` e `/api/integration`, nessun plugin provider si carica e `opencode models` risponde `UnexpectedStatus: 500` (visto il 2026-12-07 su macOS, scritto dal refresh OAuth del MCP datadog).

La difesa sta in due pezzi, in quest'ordine di importanza.

| Livello                                                         | Cosa                                                                                                                                                                        | Quando agisce                                            |
| --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| Trigger SQL `credential_compact_ins` / `credential_compact_upd` | `json(NEW.value)` sulla stessa scrittura, se `json_valid` e c'è un a capo                                                                                                   | a ogni INSERT/UPDATE: la riga multi-linea non esiste mai |
| Guardia `tools/opencode-cred-guard`                             | compatta le righe esistenti con `json()`, ricrea i trigger se una migrazione li ha persi, riavvia il servizio solo se dopo la riparazione `opencode models` fallisce ancora | ogni minuto                                              |

Il guard tiene un solo backup `opencode.db.bak-guard` (stato precedente alla riparazione) e non stampa nulla quando non ha niente da fare.

| Macchina | Scheduler                                    | Cadenza | Log                                      |
| -------- | -------------------------------------------- | ------- | ---------------------------------------- |
| Linux    | `opencode-cred-guard.timer` (systemd utente) | 1 min   | journal utente                           |
| macOS    | `com.user.opencode-cred-guard` (launchd)     | 60 s    | `~/Library/Logs/opencode-cred-guard.out` |

Verifica senza toccare i dati veri: copia il DB, rompi una credenziale, punta `OPENCODE_DB` alla copia ed esegui il guard con `--dry-run` e poi senza. `--dry-run` elenca soltanto le credenziali da compattare.

```bash
OPENCODE_DB=/tmp/copia/opencode.db ~/.agents/tools/opencode-cred-guard --dry-run
```

## Escalation dei conflitti di sincronizzazione

`tools/sync-doctor` e `tools/pending-session` attuano la regola decisa il 2026-12-28: **su RED parte sempre una sessione headless con modello flash** (`builder.md`) per risolvere il conflitto, **e si apre una sessione «Unread» solo se serve un intervento dell'utente**.

| Passo | Strumento | Contratto |
| --- | --- | --- |
| 1. Diagnosi e riparazione | `tools/sync-doctor` | `opencode run … --model <flash> --archived`; `--no-agent` blocca solo per diagnosi manuale |
| 2. Rilevamento escalation | `tools/sync-doctor` | se l'agente scrive `~/.local/state/sync-doctor/ESCALATION.md` durante il run (`find -newer`, non `-nt`: bash 3.2 tronca i mtime al secondo) |
| 3. Sessione «Unread» | `tools/pending-session --open --escalation <file> --model <flash>` | nessun `--archived`, nessun `/view`; dedup per sha256 in `unread-escalation.sha`; `--escalation` assente o vuota → exit 2 |

`pending-session --open` senza `--escalation` continua ad aprire la sessione «Unread» per le osservazioni `parked` con `parked_until` (usato da `weekly-skill-review`). `--check` elenca le decisioni senza lanciare nulla.

```mermaid
flowchart LR
  T[sync-doctor.timer: 1/ora] --> D[report deterministico]
  D -->|verde o NOTE| G[RED=0: nessuna sessione]
  D -->|RED| H["opencode run --model &lt;flash da builder.md&gt; --archived"]
  H -->|risolve| F[history.log: fix → OK]
  H -->|scrive ESCALATION.md| S["pending-session --open --escalation &lt;file&gt;"]
  S --> U["sessione «Unread»: pallino blu, dedup sha256"]
```

La scelta del **modello flash** per la diagnosi e' una decisione economica misurata il 2026-12-27: il RED di sync-doctor consumava il **17,9%** della spesa pro (`$2,056` su `$11,464` di quota mensile, 33 sessioni in 7 giorni); il flash `hy4-flash` costa ~3–5× meno per la stessa attivita' di lettura di log e comandi. Con il fix `sync-doctor-guard` (che elimina i RED dei burst DNS gia' risolti) e il flash, il costo atteso scende nell'ordine di `$1–2/mese`.

Verifica: `python3 tools/tests/test_sync_doctor.py -v` (16 casi) e `python3 tools/tests/test_pending_session.py -v` (4 casi), 20 test verdi su Linux e macOS.

## Capability OpenSpec `sync-doctor-guard`

Il contratto del verdetto e' formalizzato in `~/openspec/specs/sync-doctor-guard/spec.md`, nato dalla change archiviata `~/openspec/changes/archive/2026-12-27-sync-doctor-probe-stallo/`.

Il principio: il log di `git-sync-rs` e' **error-only**, quindi l'ultimo errore non si cancella e non porta alcun segnale di guarigione. Una finestra temporale misura "quando e' successo l'ultimo errore", non "sta succedendo adesso": il probe emetteva ROSSO anche a rete gia' tornata (misurato: rosso alle 15:01, ancora rosso alle 15:04 con `git fetch` rc=0 su 6 repo, NOTE alle 15:11). Il ramo fetch/push richiede quindi **anche** una prova di stato dal vivo (`git fetch` rc=0 e repo allineato), calcolata una sola volta e riusata per la riga di allineamento; i due guasti autostabilizzanti (commit bloccata, stato `unsafe`/`Merging`) restano rossi a prescindere.

## Resolver DNS con backup pubblico (`dns-fallback`)

I burst ricorrenti di `Could not resolve host: github.com` venivano dal **resolver unico del gateway** (`10.104.165.56`), senza fallback. Il tool `~/.local/bin/dns-fallback` (sorgente chezmoi `dot_local/bin/private_executable_dns-fallback`, hook `run_onchange_after_dns-fallback.sh.tmpl`) mette in coda `1.1.1.1` e `9.9.9.9` lasciando il gateway primario, su Linux via `nmcli` e su macOS via `networksetup`.

| Opzione | Effetto |
| --- | --- |
| `dns-fallback` | applica/verifica il fallback (idempotente, scarta resolver che non rispondono) |
| `dns-fallback --check` | segnala la deriva senza modificare nulla |

Tre trappole misurate e codificate nel tool:

1. `FallbackDNS=` in `resolved.conf` e' **inerte** quando esiste un resolver per-link (`resolved.conf.5`: «only used if no other DNS server information is known»): il fallback va messo nello stesso elenco per-link del DHCP.
2. `nmcli -t -f IP4.DNS device show` elenca i DNS di **tutti** i device: il primo e' `100.100.100.100` (Tailscale MagicDNS), che risolve i nomi `~ts.net` e **non** quelli pubblici — non va mai messo in testa.
3. `nmcli con modify` cambia il profilo ma non la connessione attiva: serve `nmcli con up`, e la lista effettiva va letta da `resolvectl dns <device>` (profilo + DHCP).

Suite: `test/test_dns_fallback.py` (14 casi in sandbox) e `test/test_dns_fallback_e2e.py` (2 casi reali, opt-in `DNS_FALLBACK_E2E=1`, ripristina sempre lo stato). Failover verificato: con `192.0.2.1` (TEST-NET-1) come primario, la risoluzione pubblica regge via `1.1.1.1`.

## Prevenzione strutturale dei `__pycache__`

Il gate `validate-skill-bundle.py` scansiona la tree **fisica**, non git: i `.pyc` gitignored restano sul disco e fanno fallire il gate (osservazioni 0011/0012/0016, 22 `.pyc` in 4 directory). La pulizia una tantum non basta: `run_onchange_after_no-pycache.sh.tmpl` scrive `no_pycache.pth` (`sys.dont_write_bytecode = True`) nella user-site di Python.

Si usa un `.pth` e **non** `sitecustomize.py`: su macOS il `sitecustomize.py` di Homebrew ha precedenza su quello della user-site e lo rende inerte, mentre i `.pth` girano dopo `sitecustomize`. Verificato su Linux 3.15 e macOS 3.14.

## Cadenza e modelli dei controlli automatici

| Servizio | Cadenza | Modello LLM | Costo misurato |
| --- | --- | --- | --- |
| `sync-doctor.timer` | 1/ora; headless solo su RED | flash (`builder.md`) | `$5,258` storico (65 sessioni col pro), `$2,056` ultimi 7 gg (33 sessioni) |
| `weekly-skill-review.timer` | lunedì 09:00 (+10 min random) | flash (`builder.md`) | ~`$0,2–0,5`/corsa |
| `opencode-model-autoswitch.timer` | lunedì 08:15 (era 2×/giorno) | `classifier` (flash) | ~`$0,06` su 26 sessioni |
| `opencode-cred-guard`, `mem-sync`, `auto-annesso`, watcher | 1–15 min | nessuno | `$0` |

Le sessioni headless di diagnosi usano il **flash**, mai il pro: il pro (`planner.md`) e' per architettura e pianificazione, non per leggere log ed eseguire comandi.

## GUI Rune: perché non si pinna una sessione dal codice

La GUI desktop (`/usr/bin/opencode`, store `~/.local/share/rune-opencode.stable/opencode.sqlite`) e' un processo diverso dal servizio CLI (`127.0.0.1:49374`, `~/.local/share/opencode/opencode.db`). Indagazione del 2026-12-27/28, con evidenze riproducibili:

- la GUI tiene `state` (`navigation.pins`, `session_preview`, `tabs`, `lastProjectID`) **in memoria** e sovrascrive il DB quando chiude/riavvia: qualunque `UPDATE` a GUI aperta viene perso;
- `navigation.pins` scritto a GUI chiusa **sopravvive al riavvio**, ma la sezione **Pinned** e' filtrata sul progetto attivo (`lastProjectID.local`) e puo' non aggiornare la renderizzazione fino a un'azione Pin/Unpin dall'UI;
- non esiste una route HTTP per il pin (l'azione `session.pin.toggle`, `ctrl+f`, e' TUI-side), ne' tool di input Wayland installati per automatizzarla.

**Decisione**: non pinnare. `pending-session --open` crea una sessione visibile, non archiviata e **non letta** nel progetto attivo: compare in **Unread** con il pallino blu, che cattura l'attenzione senza dipendere dalla renderizzazione di Pinned.

## Cosa non c'è (di proposito)

Sub-agent, comandi, istruzioni con `applyTo`, hook, plugin e temi non hanno uno standard condiviso: restano nelle cartelle native di ogni agente (`~/.config/opencode/`, `~/.claude/`, `~/.codex/`, `.cursor/`, `.github/`). Le istruzioni portabili, se serviranno, si scrivono in `AGENTS.md`.
