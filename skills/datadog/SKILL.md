---
name: "datadog"
description: >-
  Datadog dal terminale con `~/.agents/tools/ddctl`: elenco e dettaglio dei
  monitor, creazione e aggiornamento da payload JSON, mute e downtime, query
  metriche, chiamate grezze a qualsiasi tool MCP. Include la gestione della
  credenziale OAuth (rinnovo automatico con lock e confronto-e-scambio) e le
  trappole dell'API dei monitor.
---

# Datadog

Due superfici per la stessa cosa: i **tool MCP nativi** (`search_datadog_monitors`,
`get_datadog_metric`, `execute_code`, ...) quando la sessione li ha iniettati, e
**`ddctl`** quando non ci sono o serve uno script. `ddctl` non reinventa nulla:
parla lo stesso protocollo MCP del server `https://mcp.datadoghq.eu/v1/mcp`.

Regola pratica: **prima guarda se i tool `datadog_*` sono nel contesto**. Se non ci
sono, non ricostruire client JSON-RPC e non andare a leggere token a mano: `ddctl`.

## Credenziale e rinnovo

| Cosa              | Dove                                                                                    |
| ----------------- | --------------------------------------------------------------------------------------- |
| Credenziale OAuth | `~/.local/share/opencode/opencode.db`, tabella `credential`, riga con `label='datadog'` |
| Token endpoint    | `https://app.datadoghq.eu/api/v2/oauth2/token` (site EU)                                |
| Refresh           | automatico quando mancano meno di 300 s, alla prima chiamata utile                      |

Il rinnovo **non va messo in cron**: ruotare il refresh token mentre l'app lo usa la
costringe a rifare il login. `ddctl` prende un lock esclusivo e riscrive la
credenziale solo se nel frattempo nessun altro l'ha cambiata (confronto-e-scambio
sul valore di `refresh`); se l'app ha già rinnovato, usa il suo token.

Se il refresh viene rifiutato (`invalid_grant`), la credenziale è da riautenticare:
apri una sessione con l'MCP Datadog attivo e fai un uso qualsiasi che forzi il login.

```bash
ddctl doctor          # URL, handshake, numero di tool, secondi residui del token
ddctl token           # solo la scadenza
ddctl token --refresh # forza il rinnovo (raro: serve solo a diagnosticare)
```

## Comandi

| Comando                                              | A cosa serve                                             |
| ---------------------------------------------------- | -------------------------------------------------------- |
| `ddctl tools [--filter REGEX]`                       | elenco dei 39 tool MCP disponibili                       |
| `ddctl call TOOL JSON`                               | chiamata grezza; `-` legge il JSON da stdin              |
| `ddctl monitors [--service S] [--status S] [--json]` | tabella compatta; default `service:hub_comunicazioni*`   |
| `ddctl monitor ID`                                   | dettaglio con `options` (che la ricerca non restituisce) |
| `ddctl verify FILE`                                  | controlla un payload prima dell'invio                    |
| `ddctl create FILE [--dry-run]`                      | crea un monitor dal payload                              |
| `ddctl update ID FILE [--dry-run]`                   | aggiorna query, tag, messaggio, options                  |
| `ddctl mute ID`                                      | silenzia senza scadenza (sconsigliato)                   |
| `ddctl downtime ID --for 2h --message "..."`         | silenzia a tempo: la forma corretta                      |
| `ddctl undowntime ID`                                | annulla un downtime                                      |
| `ddctl delete ID --yes`                              | elimina (irreversibile)                                  |
| `ddctl metric QUERY [--from now-1h]`                 | serie temporali, stampa solo il blocco dati              |

Esempi:

```bash
ddctl monitors --service 'hub_comunicazioni*' --status Alert
ddctl monitor 132789220 | jq '.query, .options.thresholds'
ddctl metric 'min:system.processes.number{process_name:crx_quickstart}' --from now-30m
ddctl call search_datadog_spans '{"query":"service:sisweb type:sql","from":"now-1h"}'
ddctl create payload.json --dry-run # guarda il body API prima di scrivere
```

## Metodo di lavoro

1. **Leggi prima**: `ddctl monitor ID` per vedere query e opzioni reali; la ricerca non
   le restituisce e si finisce a discutere di valori che non esistono.
2. **Scrivi con `--dry-run`** quando il payload è nuovo o modificato.
3. **Verifica dopo**: stato, tag, `options`, e per le metriche che il valore arrivi.
4. **Non cancellare** un monitor che non hai creato tu senza conferma esplicita.
5. Un allarme falso si spegne con `downtime`, non con `mute`: il mute senza scadenza
   resta lì per mesi e nessuno se ne ricorda.

## Convenzioni dei payload

I monitor di un progetto vivono come file JSON (`datadog_payload/import_json/*.json`),
in stile API con chiavi `snake_case`: `notify_no_data`, `new_group_delay`,
`evaluation_delay`. `ddctl create` / `update` convertono in camelCase e **scartano**
ciò che l'API rifiuterebbe, stampando una nota.

| Chiave             | Nota                                                            |
| ------------------ | --------------------------------------------------------------- |
| `thresholds`       | obbligatoria su `query alert` e `metric alert`                  |
| `new_group_delay`  | valida **solo** sui multi-alert (`by {…}` nella query)          |
| `evaluation_delay` | secondi di ritardo sulla valutazione, utile per le metriche DBM |
| `notify_no_data`   | `true` solo per gli heartbeat                                   |
| `silenced`         | `{"*": null}` = mute permanente                                 |

Per il progetto HUB Comunicazioni i tag canonici sono sette:
`team:som-sa`, `tipo:sistemistico`, `tower:corporate`, `env:produzione`,
`source:zabbix`, `service:hub_comunicazioni[_danni|_vita]`,
`servizio_operativo:pv_hub_comunicazioni[_danni|_vita|_all]`.
La fonte aggiornata è `poste_vita/hub_comunicazioni/STATO_MIGRAZIONE.md`.

## Trappole, tutte verificate

| Trappola                  | Fatto                                                                                                            |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Valori dei tag            | **case-sensitive**: `host:rmpv-lhubdgp01` = NO DATA, `host:RMPV-LHUBDGP01` funziona                              |
| Cambio tipo monitor       | l'API risponde `400 Monitor type change not allowed`: serve create + delete                                      |
| `muteMonitor`             | non esiste nell'SDK; il mute si fa con `options.silenced`                                                        |
| Smutare                   | **non funziona** via `updateMonitor` (lo scope resta): si usa la UI, oppure un `downtime` che scade              |
| `search_datadog_monitors` | pagina a 20 risultati: senza `start_at` si vede solo la prima pagina                                             |
| JSON dei tool             | a volte contiene control character: `json.JSONDecoder(strict=False)`                                             |
| Opzioni complete          | solo `execute_code`/`execute_code_write` con l'SDK le leggono; la ricerca le omette                              |
| Downtime senza monitor    | `scope:["*"]` e `monitor_id:null` silenzia **tutto**: `ddctl` annulla da solo se `monitorId` non viene applicato |
| Check `process`           | soglie `.inf` supportate solo da process 5.5.x; su 5.2.0 vanno omesse                                            |
| `windows_service`         | dipende dalla versione dell'Agent e dal nome del servizio, non dal Display Name                                  |
| `http_check` dietro proxy | con `proxy:` globale in `datadog.yaml` ogni check passa dal proxy; un URL interno fallisce con `Tunnel connection failed: 303`. Firma: `can_connect=0` **senza** `response_time` e **senza** `days_left`. Fix: `skip_proxy: true` nell'istanza, o `no_proxy` in `datadog.yaml` per tutti i check |

## Cosa non fare

- Non mettere il refresh in cron.
- Non stampare token o refresh in chat o nei log.
- Non usare `execute_code` per un'operazione che un tool dedicato fa già: si perde la
  validazione degli argomenti.
- Non scrivere un monitor nuovo quando basta `update` dello stesso.
- Non fidarsi di uno stato letto prima di una modifica appena fatta: rileggi.
