---
name: superproductivity
description: Legge e modifica i task di Super Productivity (app desktop) della macchina locale - task di oggi, ricerca, creazione, completamento, archiviazione, tempo tracciato, progetti e tag - chiamando la Local REST API con il wrapper `sp-api`. Usa questa skill quando la richiesta riguarda i task dell'utente ("cosa ho da fare oggi", "aggiungi un task", "segna come fatto", "quanto tempo ho passato su X") o i suoi progetti/tag.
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

## Se `sp-api` non c'e'

E' uno script chezmoi (`dot_local/bin/executable_sp-api`): `chezmoi apply ~/.local/bin/sp-api`.
Su macOS via ssh non interattivo `~/.local/bin` non e' nel PATH: chiama il path assoluto.
