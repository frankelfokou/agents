---
id: 17
title: "http_check dietro proxy globale dell'Agent: ProxyError 303, la trappola manca nella tabella"
status: actioned
type: open-source
skill: [datadog]
proposes_skill: []
target_file: []
siblings_checked: "nessuna famiglia registrata per datadog in skill-observations/skill-families.md (verificato: grep -i datadog = 0 righe; famiglie presenti: presentation, visual-art, artifact-response); nessun sibling applicabile"
area: "Trappole — http_check e proxy dell'Agent"
date: 2026-12-14
session_context: "Migrazione alert HUB Comunicazioni: http_check su RMPV-LHUBVGP01 riportava can_connect=0 senza response_time"
parked_until:
resolved: 2026-12-21
resolution: "datadog: applied, staged at skill-updates/2026-12-21/datadog (interactive review 2026-12-21); not installed"
reference:
commands_verified: 'run `sudo -u dd-agent datadog-agent check http_check` → message: ProxyError(''Unable to connect to proxy'', OSError(''Tunnel connection failed: 303 See Other'')), http.ssl_cert status 3 GeneralProxyError(); run `sudo grep -nE "^proxy:|^ *http:|^ *https:|^ *no_proxy:" /etc/datadog-agent/datadog.yaml` → righe 58-60 con proxy http/https = http://10.63.96.100:8080; run `curl -k -sS` dalla stessa shell → 200 in 146 ms; NON RUN: il fix `skip_proxy: true`'
next_actor:
use_evidence:
escalated:
---

**Issue:** Su RMPV-LHUBVGP01 (agent 7.73.3) l'istanza `http_check` riportava `http.can_connect` CRITICAL con `Tunnel connection failed: 303 See Other` e `http.ssl_cert` UNKNOWN con `GeneralProxyError()`, mentre `curl -k` dallo stesso host rispondeva `200` in `146 ms`. Causa: `datadog.yaml` ha un `proxy:` globale (`http://10.63.96.100:8080`) e `http_check` lo usa per default; il proxy non riesce a fare tunnel verso l'host interno. La prima ipotesi è andata al certificato TLS (che era comunque scaduto), perdendo un turno: la tabella "Trappole, tutte verificate" della skill non nomina il proxy.

**Suggested improvement:** aggiungere una riga alla sezione "Trappole, tutte verificate" di `skills/datadog/SKILL.md`: con `proxy:` in `datadog.yaml` ogni `http_check` passa dal proxy; un URL interno fallisce con `Tunnel connection failed: 303` e la firma è `can_connect=0` **senza** `response_time` e **senza** `days_left`. Fix: `skip_proxy: true` nell'istanza, oppure `no_proxy` nel `datadog.yaml` se si vuole il comportamento per tutti i check.

**Principle:** quando un check riporta DOWN ma mancano le metriche che richiedono una richiesta completata (tempo di risposta, ispezione del certificato), il fallimento è a monte dell'applicazione — proxy, DNS o handshake — e solo il messaggio del check distingue le cause: leggerlo prima di formulare ipotesi.
