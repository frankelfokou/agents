---
id: 21
title: "Install plugin: servono la sotto-scheda Community e il toggle di abilitazione"
status: actioned
type: open-source
skill: [superproductivity]
proposes_skill: []
target_file: []
siblings_checked: "nessuna famiglia in skill-families.md: superproductivity non ha sibling"
area: "sp-plugin-install.py / procedura di installazione plugin (SKILL.md §Plugin)"
date: 2026-12-16
session_context: "automazione tag lavoro con plugin custom sp-lavoro-autotag su Super Productivity 20.3.2"
parked_until: ""
resolved: 2026-12-21
resolution: "superproductivity: applied, staged at skill-updates/2026-12-21/superproductivity (interactive review 2026-12-21); not installed"
reference: ""
commands_verified: "sp-plugin-install.py <zip> con sotto-scheda attiva Features → TimeoutError plugin file input (20s); click Community → input[type=file][accept=.zip] presente; dopo upload il plugin è in SUPPluginCache.plugins ma non in state.pluginMetadata; click sul toggle mat-slide-toggle → aria-checked true e taskCreated scatta; grep sp-lavoro-autotag su *.ldb = 0, su *.log = 4"
next_actor: ""
use_evidence: ""
escalated: ""
---

**Issue:** `sp-plugin-install.py` cerca `input[type=file][accept=".zip"]` dopo aver cliccato la voce "Plugins", ma il campo vive solo nella sotto-scheda **Community** di Settings → Plugins (la default è Features): senza quella attiva lo script va in `TimeoutError: timeout waiting for plugin file input`. Inoltre l'upload lascia il plugin in cache (`SUPPluginCache.plugins`) ma **non abilitato**: non compare in `state.pluginMetadata` e gli hook non scattano finché non si sposta il toggle della riga. La verifica suggerita (grep sui `.ldb`) dà 0: i dati nuovi stanno nel `.log`.

**Suggested improvement:** In SKILL.md §Plugin: (a) fare clic sulla sotto-scheda Community prima di lanciare lo script, o aggiungere quel passo allo script; (b) dopo l'upload spostare il toggle della riga `li[data-plugin-id="<id>"]` e verificare la presenza in `state.pluginMetadata`; (c) nella verifica IndexedDB includere `*.log` oltre a `*.ldb`.

**Principle:** "installato" e "abilitato" sono due stati distinti di un plugin: fermarsi all'upload lascia il codice in cache e gli hook inerti.
