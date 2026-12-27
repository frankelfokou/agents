---
name: "superproductivity"
description: >-
  Task di Super Productivity via Local REST API (`sp-api`): task di oggi,
  ricerca, creazione, completamento, archiviazione, tempo tracciato, progetti,
  tag, abitudini; plugin via CDP (`sp-plugin-install.py`).
---

# Super Productivity

Super Productivity e' un'app desktop; i dati si leggono e si scrivono da fuori solo con la
**Local REST API** su `http://127.0.0.1:3876`. Il wrapper `sp-api` fa l'autenticazione,
il resto lo fai con path e JSON.

## Prerequisiti (verifica prima di dire che non funziona)

1. L'app e' aperta. `sp-api /health` deve rispondere
   `{"ok":true,"data":{"server":"up","rendererReady":true}}`.
2. **Local REST API** attiva su *questa* macchina: e' un setting locale (Settings -> Misc),
   non sincronizzato: puo' essere attiva su Linux e spenta sul Mac.
3. Il token lo legge `sp-api` dal file 0600 dell'app, quindi non va passato: non incollarlo
   in comandi, log o config.

`{"ok":false,"error":{"code":"UNAUTHORIZED"}}` = token sbagliato o rigenerato;
`{"ok":false,"error":{"code":"API_DISABLED"}}` = interruttore spento;
errore di connessione = app chiusa o altra porta.

## Uso

```bash
sp-api /health                                   # liveness (unico endpoint senza auth)
sp-api GET '/tasks?tagId=TODAY'                   # i task di oggi
sp-api GET '/tasks?query=riunione&includeDone=false'
sp-api /tasks/A9lFM3ysVr6VaurtGxuRv               # un task
sp-api /projects                                  # id -> nome dei progetti
sp-api /tags
sp-api POST /tasks '{"title":"Comprare il pane","projectId":"INBOX_PROJECT"}'
sp-api PATCH /tasks/<id> '{"isDone":true}'
sp-api POST /tasks/<id>/start                     # imposta come task corrente
sp-api POST /tasks/<id>/archive
echo '{"title":"x"}' | sp-api POST /tasks -        # body da stdin
```

Risposte sempre `{ok,data}` oppure `{ok:false,error:{code,message}}`. Filtra con `jq` o con
`python3 -c` invece di stampare elenchi interi: un `/tasks` completo e' rumoroso.

| Metodo | Path | Note |
| --- | --- | --- |
| GET | `/tasks` | `query`, `projectId`, `tagId` (`TODAY` per oggi), `includeDone`, `source=active\|archived\|all` |
| GET | `/tasks/:id` | `?include=issueUrl` per il link al provider |
| POST | `/tasks` | `title` obbligatorio; `notes`, `projectId`, `tagIds`, `dueDay`, `dueWithTime`, `deadlineDay`, `timeEstimate`, `isDone`; `parentId` crea un subtask |
| PATCH | `/tasks/:id` | aggiorna; `isDone`, `dueDay`, `deadline*`, `projectId` (sposta anche i subtask) |
| DELETE | `/tasks/:id` | elimina |
| POST | `/tasks/:id/start` | task corrente |
| POST/PUT | `/tasks/:id/time` | `{"date":"YYYY-MM-DD","duration":ms}` aggiunge / imposta il tempo del giorno |
| POST | `/tasks/:id/archive` \| `/restore` | solo task di primo livello |
| GET | `/projects`, `/tags`, `/status`, `/focus` | |
| GET/POST | `/task-control/current`, `/task-control/stop` | |
| GET | `/simple-counters`, `/simple-counters/:id` | abitudini e counter: `type` `ClickCounter` o `StopWatch`, `countOnDay` = valore per giorno |
| PUT | `/simple-counters/:id/value` | `{"value":n}` (+ `date` opzionale) valore assoluto del giorno, intero >= 0, non oltre oggi |
| POST | `/simple-counters/:id/increment` | `{"by":n}` conta in su **oggi**; solo `ClickCounter` |
| GET/POST | `/task-repeat-cfgs` | lista (`?projectId=`), crea: `{"taskId":...,"quickSetting":...}` |
| GET/PATCH/DELETE | `/task-repeat-cfgs/:id` | `quickSetting`, `startDate`, `repeatCycle`, `repeatEvery`, `isPaused`, `skipOverdue`, `repeatUntilDay` |

## Trappole

- **`dueDay` e `deadlineDay` sono date di calendario `YYYY-MM-DD`**: `"tomorrow"` o
  `2026-02-30` danno 400 `INVALID_INPUT`. Gli istanti (`dueWithTime`, `deadlineWithTime`,
  `deadlineRemindAt`) sono epoch **millisecondi**.
- **Short syntax sui titoli**: `POST /tasks` e il `PATCH` che cambia solo il titolo
  interpretano `#tag`, `+Progetto`, `30m` secondo le impostazioni dell'utente e li tolgono
  dal titolo. Per un titolo letterale aggiungi `"isIgnoreShortSyntax": true`.
- **`PATCH` non riassegna**: `parentId` e `subTaskIds` danno 400 `UNSUPPORTED_FIELD`;
  per spostare un task tra progetti si cambia `projectId`, per ri-parentare bisogna
  cancellare e ricreare.
- **Il tempo si timbra sui subtask**: su un task con subtask `POST /time` da 400.
  `PATCH timeSpent` non aggiorna `timeSpentOnDay` e viene sovrascritto.
- **"Oggi" e' il giorno logico dell'app** (rispetta l'impostazione di inizio giornata):
  non calcolarlo a mano, usa `tagId=TODAY`.
- **`projectId: "INBOX_PROJECT"`** e' l'Inbox; gli id dei progetti si leggono da `/projects`
  (`title`), non si inventano.
- **`plannedAt` non e' il Planner**: e' un alias legacy, mappato su `dueWithTime` e poi
  eliminato (PATCH `plannedAt` -> `dueWithTime` con lo stesso epoch, `dueDay` invariato,
  verificato il 2026-11-30). Per pianificare un giorno usa `dueDay`, che e' una data di
  calendario.
- **`increment` vale solo su `ClickCounter`**: su uno `StopWatch` da 400 `INVALID_INPUT`;
  il suo valore si scrive in millisecondi con `PUT /simple-counters/:id/value`.
- **`PUT /simple-counters/:id/value` con `0` lascia la chiave**: `countOnDay` conserva
  `"YYYY-MM-DD": 0`. Non c'e' endpoint per cancellare un giorno.

## Abitudini e ricorrenze

Abitudini e counter sono la stessa entita' (`/simple-counters`): `countOnDay` e' la mappa
giorno -> valore, per uno `StopWatch` il valore e' in millisecondi e `streakMinValue` e' la
soglia della serie (es. `1800000` = 30 minuti).

```bash
sp-api GET /simple-counters                                  # id, type, streak, countOnDay
sp-api PUT /simple-counters/<id>/value '{"value":3}'         # valore di oggi
sp-api PUT /simple-counters/<id>/value '{"value":2,"date":"2026-11-27"}'   # correzione/backfill
sp-api POST /simple-counters/<id>/increment '{"by":2}'       # +2 su oggi
```

Task ricorrenti: `POST /task-repeat-cfgs` non crea un task nuovo, rende ricorrente quello
indicato da `taskId`. `quickSetting` (`DAILY`, `WEEKLY_CURRENT_WEEKDAY`,
`MONTHLY_CURRENT_DATE`, `MONTHLY_FIRST_DAY`, `MONTHLY_LAST_DAY`, `MONTHLY_NTH_WEEKDAY`,
`MONDAY_TO_FRIDAY`, `CUSTOM`) calcola `repeatCycle`, `repeatEvery` e i giorni; con `CUSTOM`
li passi espliciti (`repeatCycle`, `repeatEvery`, `monday`...`sunday`). Orario di avvio e
reminder vengono dal task.

```bash
sp-api POST /task-repeat-cfgs '{"taskId":"<id>","quickSetting":"MONDAY_TO_FRIDAY"}'
sp-api GET '/task-repeat-cfgs?projectId=<id>'
sp-api PATCH /task-repeat-cfgs/<id> '{"isPaused":true}'
sp-api DELETE /task-repeat-cfgs/<id>        # scollega anche i task gia' generati
```

## Plugin: installare uno ZIP senza GUI

`sp-plugin-install.py` nella cartella della skill (solo stdlib: gira anche sul Mac, che non ha
node) apre `#/config`, entra nella sezione Plugin, passa lo ZIP all'input file via CDP e
conferma il dialog di sicurezza. Serve riavviare l'app con la porta di debug:

```bash
# Linux, flatpak
flatpak kill com.super_productivity.SuperProductivity
setsid nohup flatpak run com.super_productivity.SuperProductivity --remote-debugging-port=9222 \
  >/tmp/sp-debug.log 2>&1 < /dev/null &

# macOS, via ssh senza RemoteCommand
osascript -e 'quit app "Super Productivity"'
open -na "/Applications/Super Productivity.app" --args --remote-debugging-port=9222

python3 ~/.agents/skills/superproductivity/sp-plugin-install.py <plugin>.zip
```

Poi chiudi e riapri **senza** il flag: non serve tenere aperta una porta di debug su ogni avvio.

- La sotto-scheda **Community** (non Features, che è la default) deve essere attiva prima di lanciare
  lo script: senza di essa `input[type=file][accept=".zip"]` non esiste e lo script va in `TimeoutError`.
- **Installato ≠ abilitato**: dopo l'upload il plugin sta in `SUPPluginCache.plugins` ma non in
  `state.pluginMetadata`; gli hook non scattano finché non si sposta il toggle della riga
  `li[data-plugin-id="<id>"]` (`aria-checked` → `true`). Verificare la presenza in `state.pluginMetadata`.

- L'installazione **non si sincronizza** fra i device: va ripetuta su ogni macchina.
- I plugin si aggiornano reinstallando lo stesso `id`; il dialog di rischio compare a ogni
  upload e sul Mac puo' metterci ~5 s a comparire (lo script aspetta fino a 20 s).
- La voce di menu e' "Plugins" in inglese ma "Plugin" (singolare) in italiano.
- Evitare id che finiscono in `tag`: il route `/plugins/<id>/index` contiene allora la sequenza
  `tag/` e `WorkContextService` (`urlAfterRedirects.match(/tag\/.+/)`) tratta la vista come contesto
  tag, con crash `No tag <id>`. Verificare nel test del manifest che `id + '/index'` non contenga `tag/`.
- Verifica senza GUI: IndexedDB **`SUPPluginCache`**, store `plugins`, con `manifest` salvato
  come **stringa JSON**. A app chiusa, `grep -ac <plugin-id>` sui file `*.log` **e** `*.ldb` in
  `~/.var/app/com.super_productivity.SuperProductivity/config/superProductivity/IndexedDB/file__0.indexeddb.leveldb`
  (Linux) o `~/Library/Application Support/superProductivity/IndexedDB/file__0.indexeddb.leveldb` (Mac).

## MCP: esiste, ma sta spento

L'app espone anche un endpoint MCP su `/mcp` (`http://127.0.0.1:3876/mcp`) con 6 tool
(`get_status`, `list_tasks`, `get_task`, `list_projects`, `list_tags`, `create_task`).
Costa ~1.470 token di schemi a ogni sessione per meno capacita' (leggere + creare in Inbox),
quindi in OpenCode e' configurato ma `disabled`. La chiave MCP e' un credenziale diverso dal
token REST: prefisso `sp_mcp_`, si genera in Settings -> *Enable assistant access* ->
*Generate access key* (il campo "Access Token" in cima al pannello NON va bene per `/mcp`),
e l'app ne conserva solo lo SHA-256 in `assistant-access-verifier`. Per accenderlo: togliere
`"disabled": true` da `mcp.servers.super-productivity` nel template chezmoi
`dot_config/opencode/opencode.json.tmpl` e fare `chezmoi apply`.

## Plugin AI Assistant: OpenCode Go passa da un proxy

Il plugin `ai-assistant` manda solo `Content-Type` e `Authorization`, mentre
`https://opencode.ai/inference/go/openai/v1` pretende `x-opencode-session` e risponde
`400 MissingSessionID` (accetta anche `x-session-id` o `x-conversation-id`). Non ha campi per
header custom, quindi la configurazione diretta non puo' funzionare. Soluzione installata:
`sp-ai-proxy` (chezmoi `dot_local/bin/executable_sp-ai-proxy` + unit
`dot_config/systemd/user/sp-ai-proxy.service`), loopback `127.0.0.1:3877`, legge la chiave Go
dalla `credential` di `~/.local/share/opencode/opencode.db`, aggiunge l'header con un id
stabile in `~/.local/state/sp-ai-proxy/session` e inoltra `/v1/{chat/completions,models,...}`.

Nel plugin: Base URL `http://127.0.0.1:3877/v1`, API Key qualunque (es. `local`), modello
`gpt-6-luna` (0.10/0.50 $ per 1M, tool calling, ctx 1.05M). Verifica:
`journalctl --user -u sp-ai-proxy -n 3 -o cat` deve mostrare `200 ... tokens=`; l'unit e'
`enabled`, quindi parte al login. Su macOS c'e' l'agente
`private_Library/LaunchAgents/com.user.sp-ai-proxy.plist.tmpl` (`RunAtLoad` + `KeepAlive`,
python 3.14 di Homebrew, log in `~/Library/Logs/sp-ai-proxy.*`), da caricare una volta con
`launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.user.sp-ai-proxy.plist`.
La configurazione del plugin non e' garantita sincronizzata: va verificata su ogni macchina.

Formattazione: il `renderMarkdown` del plugin (1.7.0) converte in `<li>` solo le righe che
iniziano esattamente con `- `, quindi le liste annidate del modello (`  - voce`) restano testo
con il trattino. Patch locale (per device, in IndexedDB `SUPPluginCache` > `plugins` >
`ai-assistant`, campo `indexHtml`): il blocco `// Unordered lists` accetta indentazione e
aggiunge `margin-left` alle voci di secondo livello. L'originale e' salvato in `localStorage`
sotto `__ai_assistant_orig_indexHtml`; reinstallare o aggiornare il plugin la cancella.
Script: `patch-ai-renderer.py` (idempotente, CDP sulla porta 9222; usa `cdp.py`).

## Se `sp-api` non c'e'

E' uno script chezmoi (`dot_local/bin/executable_sp-api`): `chezmoi apply ~/.local/bin/sp-api`.
Su macOS via ssh non interattivo `~/.local/bin` non e' nel PATH: chiama il path assoluto.
