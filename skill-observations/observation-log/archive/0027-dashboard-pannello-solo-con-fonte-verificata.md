---
id: 27
title: "Dashboard: proporre un pannello solo con la fonte dati verificata a monte"
status: actioned
type: internal
skill: [dashboards]
proposes_skill: []
target_file: []
siblings_checked: "artifact-response: archify, ui, dashboards, frontend-slides, canvas-design, diagram-design, web-artifacts-builder — dashboards aggiunto; altri esclusi (producono artefatti visivi, non pannelli di monitoraggio)"
area: "analisi documentazione -> proposta pannelli"
date: 2026-12-21
session_context: "Analisi documenti iniziativa 145806 per eventuali pannelli Grafana/Datadog sul monitoraggio rinnovi online"
parked_until: ""
resolved: 2026-12-21
resolution: "dashboards: applied, staged at skill-updates/2026-12-21/dashboards (interactive review 2026-12-21); not installed"
reference: ""
commands_verified: "run: ~/.agents/tools/ddctl call get_datadog_dashboard {dashboard_id: m84-xji-j5j} -> dashboard con 9 gruppi, query data_source spans e metrics; run: ~/.agents/tools/ddctl call search_datadog_spans {query: @RINNOVO_WEB:*, from: now-7d} -> count 0; run: ~/.agents/tools/ddctl call get_datadog_metric_context custom.adx.polizze -> tag type, sezione senza canale"
next_actor: ""
use_evidence: ""
---

**Issue:** Proponendo pannelli di monitoraggio a partire da requisiti funzionali (documenti 145806), ho elencato pannelli Grafana/Datadog senza verificare che metrica, tag o log esistessero; l'utente ha chiesto come si sarebbero riempiti. La verifica successiva in Datadog mostra spans esistenti per le chiamate Linear ma nessun attributo di canale (`@RINNOVO_WEB` = 0 risultati in 7 giorni) e metrica `custom.adx.polizze` con soli tag `type` e `sezione`.

**Suggested improvement:** Nella skill `dashboards` (e in ogni proposta di pannelli): per ogni pannello dichiarare la fonte dati verificata con query reale e classificare in tre colonne — alimentabile ora da telemetria esistente, richiede strumentazione (tag/log/metrica da emettere), richiede export o DB. Un pannello senza fonte verificata non entra nella proposta.

**Principle:** Un requisito funzionale dice cosa misurare, non che il dato sia disponibile: la fonte dati si verifica prima di disegnare il pannello.
