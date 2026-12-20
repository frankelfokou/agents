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
│   ├── tests/test_mem_sync.py        # test esaustivi della fusione
│   └── tests/test_worker_partitions.py  # test del gate worker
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

| Caso | Esito |
| --- | --- |
| Fatti con `updated_at` diverso | vince il più recente |
| Pari `updated_at`, contenuto diverso | vince la chiave maggiore di `(hash, body)`: **lo stesso lato su ogni macchina**, indipendentemente dall'ordine di import |
| Cancellazione soft (`deleted_at`) | propaga e vince se è più recente |
| Cancellazione hard (`DELETE`) | **non** propaga: il fatto rinasce dal lato che lo ha ancora. Usare il soft delete |
| Link | insieme che cresce: l'unione non perde nulla, ma un link rimosso da un lato torna |
| Riga malformata | scartata, la sync continua |

Un solo processo fa git: **`git-sync-rs`** (commit, fetch, rebase, push). `mem-sync` legge `origin/main` in sola lettura e scrive solo il proprio file: nessun `fetch`, `commit`, `pull` o `push`. Il lock è in `$TMPDIR`, mai nel repo.

## Cosa è cross-compatibile

| Elemento | Percorso | Chi lo legge |
|---|---|---|
| Skill | `skills/<id>/SKILL.md` | opencode, Codex e Cursor da `~/.agents/skills/`; Claude Code e Copilot da una cartella propria |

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
python3 tools/tests/test_mem_sync.py -v   # 37 test: fusione L2, audit, merge union della L1
python3 tools/tests/test_worker_partitions.py -v  # 20 test: gate di indipendenza dei worker
~/.agents/tools/mem-sync audit            # coerenza DB <-> specchi <-> L1, exit 1 se rotta
```

`worker-partitions` è il gate con cui `builder` decide se può lanciare `builder-worker` in parallelo: `check <manifest.tsv>` esce 0 solo se i contesti hanno file disgiunti, pattern non sovrapposti e nessun riferimento statico fra contesti (exit 1 conflitto, 2 manifest o uso). `verify <manifest.tsv> --changed <path>...` (o da stdin) controlla che ogni file cambiato stia in una sola partizione. Il manifest sono righe `<contesto>\t<pattern>[\t<comando test>]`, con un contesto `builder` per i file scritti dal padre durante il lavoro dei worker.

`validate-skill.py` controlla `SKILL.md`, frontmatter, coerenza `name`/cartella, link relativi e path di altre macchine.

`mem-sync audit` è il controllo di integrità delle due memorie. Esce `1` se trova **problemi**: fatto presente in uno specchio ma assente dal DB, marker `mem:<uid>` della L1 senza fatto o duplicato, divergenza di contenuto con lo stesso `updated_at` fra DB e `origin/main`. Gli **avvisi** (fatto da esportare o da importare, link che punta a un fatto assente) non fanno fallire il comando; `--strict` li promuove a problemi. `--storia` aggiunge la scansione di tutti gli specchi passati in git per trovare fatti spariti: legge i blob in un solo `git cat-file --batch`, quindi costa meno di un secondo anche con migliaia di commit. Se `mem-sync` è in esecuzione l'audit gira lo stesso, in sola lettura.

Gira da solo una volta a settimana: `mem-sync-audit.timer` (systemd utente, lunedì 09:15 ± 15 minuti) e `com.user.mem-sync-audit` (launchd sul Mac, lunedì 09:15). Entrambi eseguono `tools/mem-sync-audit --storia`, che scrive in `~/.local/state/mem-sync-audit.log` (Mac: `~/Library/Logs/mem-sync-audit.out`) e manda una notifica **solo** se l'audit esce diverso da 0.

`test_mem_sync.py` non tocca i dati veri: crea sandbox in directory temporanee con una copia di `tools/mem-sync` e lo schema copiato dal DB reale in sola lettura. Copre roundtrip, precedenze, commutatività (ordine di import irrilevante), cancellazioni, link, righe rotte, lettura di tutti gli specchi, l'audit (problemi e avvisi, `--strict`, `--storia`) e l'intero comportamento di `merge=union` (compreso un controllo negativo senza l'attributo).

## Guardia credenziali opencode

`tools/opencode-cred-guard` esiste per un guasto di OpenCode 2.4.5: la tabella `credential` di `~/.local/share/opencode/opencode.db` deve contenere `value` come JSON **su una riga**. Un valore indentato manda in 500 `/api/model`, `/api/provider` e `/api/integration`, nessun plugin provider si carica e `opencode models` risponde `UnexpectedStatus: 500` (visto il 2026-12-07 su macOS, scritto dal refresh OAuth del MCP datadog).

La difesa sta in due pezzi, in quest'ordine di importanza.

| Livello | Cosa | Quando agisce |
| --- | --- | --- |
| Trigger SQL `credential_compact_ins` / `credential_compact_upd` | `json(NEW.value)` sulla stessa scrittura, se `json_valid` e c'è un a capo | a ogni INSERT/UPDATE: la riga multi-linea non esiste mai |
| Guardia `tools/opencode-cred-guard` | compatta le righe esistenti con `json()`, ricrea i trigger se una migrazione li ha persi, riavvia il servizio solo se dopo la riparazione `opencode models` fallisce ancora | ogni minuto |

Il guard tiene un solo backup `opencode.db.bak-guard` (stato precedente alla riparazione) e non stampa nulla quando non ha niente da fare.

| Macchina | Scheduler | Cadenza | Log |
| --- | --- | --- | --- |
| Linux | `opencode-cred-guard.timer` (systemd utente) | 1 min | journal utente |
| macOS | `com.user.opencode-cred-guard` (launchd) | 60 s | `~/Library/Logs/opencode-cred-guard.out` |

Verifica senza toccare i dati veri: copia il DB, rompi una credenziale, punta `OPENCODE_DB` alla copia ed esegui il guard con `--dry-run` e poi senza. `--dry-run` elenca soltanto le credenziali da compattare.

```bash
OPENCODE_DB=/tmp/copia/opencode.db ~/.agents/tools/opencode-cred-guard --dry-run
```

## Cosa non c'è (di proposito)

Sub-agent, comandi, istruzioni con `applyTo`, hook, plugin e temi non hanno uno standard condiviso: restano nelle cartelle native di ogni agente (`~/.config/opencode/`, `~/.claude/`, `~/.codex/`, `.cursor/`, `.github/`). Le istruzioni portabili, se serviranno, si scrivono in `AGENTS.md`.
