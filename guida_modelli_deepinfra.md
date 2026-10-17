# Guida all'Uso dei Modelli DeepInfra per DevOps Engineer

> **Contesto d'uso:** VS Code copilot chat come harness + terminale/CLI.
> **Obiettivo:** scegliere il modello giusto per ogni task, minimizzando costo e allucinazioni su infrastruttura.

---

## Tabella di Guida

| Modello                         | ID (per `chatLanguageModels.json`)          | Costo (1M token In/Out)                                  | Contesto (In)        | Output max | Vision | Tool Calling | Caso d'Uso Ideale in VS Code Chat                                                                                                          |
| ------------------------------- | --------------------------------------------- | -------------------------------------------------------- | -------------------- | ---------- | ------ | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **DeepSeek V4.1 Flash**   | `deepseek-ai/DeepSeek-V4.1-Flash`           | **$0.20 / $0.60** (Standard) $0.16 / $0.48 (Flex)  | **1M token**   | 32K        | ✅ Sì | ✅ Sì       | **Chat quotidiana & analisi log.** Parsing di `kubectl logs`, output CI/CD, Q&A generiche. È il default più economico e veloce.  |
| **DeepSeek V4 Pro**       | `deepseek-ai/DeepSeek-V4-Pro`               | **$1.30 / $2.60** (Standard) $1.04 / $2.08 (Flex)  | **64K token**  | 64K        | ❌ No  | ✅ Sì       | **Ragionamento profondo.** Analisi complesse, diagnosi su più passaggi, problemi che richiedono catene di deduzione lunghe.         |
| **Qwen3 Coder 480B A35B** | `Qwen/Qwen3-Coder-480B-A35B-Instruct-Turbo` | **$0.22 / $1.00** (Turbo) $0.40 / $1.60 (Standard) | **262K token** | 16K        | ❌ No  | ✅ Sì       | **Agent Mode & Infrastruttura da zero.** Scrittura Terraform, Ansible, refactoring multi-file. Massima aderenza logica su HCL/YAML.  |
| **GLM-5.3**               | `zai-org/GLM-5.3`                           | **$0.45 / $2.00** (Flex) $0.90 / $4.00 (Standard)  | **1M token**   | 128K       | ❌ No  | ✅ Sì       | **Agenti SRE autonomi & debugging a lungo orizzonte.** Sessioni lunghe, esplorazione ricorsiva del progetto, memoria storica enorme. |
| **GLM-5.3 Flash**         | `zai-org/GLM-5.3-Flash`                     | **~$0.15 / $0.60** (stima)                         | **1M token**   | 32K        | ✅ Sì | ✅ Sì       | **Agent Mode multimodale.** Screenshot di dashboard, diagrammi, output grafici. Alternativa più economica a GLM-5.3 full.           |
| **Qwen3 30B A3B**         | `Qwen/Qwen3-30B-A3B`                        | **$0.12 / $0.50** (Standard) $0.096 / $0.40 (Flex) | **128K token** | 16K        | ❌ No  | ✅ Sì       | **Tool calling & micro-automazioni CLI.** K8sGPT, script Python di manutenzione, wrapper terminale. MoE veloce (3B attivi).          |
| **Kimi K2.6**             | `moonshotai/Kimi-K2.6`                      | **$0.75 / $3.50** (Standard) $0.60 / $2.80 (Flex)  | **256K token** | 16K        | ✅ Sì | ✅ Sì       | **Coding agentico multimodale.** Long-horizon coding, coding-driven design, agent swarm. Alternativa a Qwen3-Coder con vision.       |

---

## Scelta Rapida

| Se devi…                                       | Usa…                         |
| ----------------------------------------------- | ----------------------------- |
| Chattare, spiegare, analizzare log              | **DeepSeek V4.1 Flash** |
| Ragionamento profondo su problemi complessi     | **DeepSeek V4 Pro**     |
| Scrivere infrastruttura (Terraform/Ansible)     | **Qwen3 Coder 480B**    |
| Gestire una sessione agentica lunga e complessa | **GLM-5.3**             |
| Analizzare screenshot di dashboard o diagrammi  | **GLM-5.3 Flash**       |
| Fare tool calling veloce o micro-script         | **Qwen3 30B A3B**       |
| Provare un'alternativa coding multimodale       | **Kimi K2.6**           |

**Regola pratica:** se stai solo chattando → Flash. Se serve ragionamento profondo → V4 Pro. Se l'AI deve toccare l'infrastruttura → Qwen3-Coder o GLM-5.3. Se serve un tool call veloce → Qwen3-30B-A3B.

---

## DeepSeek diretto vs DeepInfra

Confronto sui modelli DeepSeek, con prezzi verificati sui listini ufficiali.

### Prezzi DeepSeek ufficiale (per 1M token)

| Voce | V4.1 Flash | V4 Pro |
| --- | --- | --- |
| Input cache hit (off-peak) | $0.003 | $0.022 |
| Input cache hit (peak) | $0.006 | $0.044 |
| Input cache miss (off-peak) | $0.15 | $0.66 |
| Input cache miss (peak) | $0.30 | $1.32 |
| Output (off-peak) | $0.60 | $1.98 |
| Output (peak) | $1.20 | $3.96 |

Le tariffe off-peak sono la metà delle peak. Le ore peak sono 01:00–04:00 e 06:00–10:00 UTC, dal lunedì al venerdì, esclusi i festivi cinesi. Tutte le altre ore sono off-peak.

### Confronto con DeepInfra

| Voce | DeepSeek ufficiale | DeepInfra | Più economico |
| --- | --- | --- | --- |
| V4.1 Flash input (cache miss) | $0.15–0.30 | $0.20 | Dipende dalla fascia |
| V4.1 Flash output | $0.60–1.20 | $0.60 | Dipende dalla fascia |
| V4.1 Flash cache hit | **$0.003–0.006** | $0.16 (Flex) | **DeepSeek** |
| V4 Pro input (cache miss) | $0.66–1.32 | $1.30 | Dipende dalla fascia |
| V4 Pro output | $1.98–3.96 | $2.60 | Dipende dalla fascia |
| V4 Pro cache hit | **$0.022–0.044** | non indicato | **DeepSeek** |

### Il fattore decisivo: la cache

La differenza sostanziale non è il prezzo di listino ma il costo delle **cache hit**:

- **DeepSeek ufficiale** applica un prezzo di cache hit molto basso ($0.003/M per Flash, $0.022/M per Pro in off-peak), circa un ordine di grandezza sotto il prezzo di input normale.
- **DeepInfra** ha una cache meno aggressiva e non espone un prezzo di cache hit per V4 Pro.

### Quando scegliere cosa

| Scenario | Scelta |
| --- | --- |
| Contesto ripetuto (chat con storico, agenti con system prompt lunghi, rilettura di file) | **DeepSeek diretto** |
| Chiamate brevi e indipendenti (generazione una-tantum, routing) | **DeepInfra** |
| Necessità di modelli non DeepSeek (Qwen3 Coder, GLM-5.3, Kimi K2.6) | **DeepInfra** |
| Necessità di vision su modelli DeepSeek | **DeepSeek diretto** (V4.1 Flash supporta vision) |
| Sessioni agentiche lunghe su questo progetto | **DeepSeek diretto** per i modelli DeepSeek, DeepInfra per gli altri |

### Configurazione consigliata

| Ruolo | Provider | Modello |
| --- | --- | --- |
| Chat, analisi, agent mode su contesto ripetuto | DeepSeek diretto | V4.1 Flash, V4 Pro |
| Coding agentico multi-file | DeepInfra | Qwen3 Coder 480B |
| Sessioni lunghe, screenshot, diagrammi | DeepInfra | GLM-5.3, GLM-5.3 Flash, Kimi K2.6 |

**Nota:** i prezzi DeepSeek sono soggetti a variazione; verificare periodicamente la pagina ufficiale `api-docs.deepseek.com/quick_start/pricing`.

---

## Configurazione di riferimento

I valori di contesto e output della tabella derivano dalla configurazione effettiva del provider:

```json
{
    "name": "DeepInfra",
    "vendor": "customendpoint",
    "apiKey": "${input:chat.lm.secret.5bb71b92}",
    "apiType": "chat-completions",
    "models": [
        {
            "id": "deepseek-ai/DeepSeek-V4.1-Flash",
            "name": "DeepSeek V4.1 Flash (Chat & Log)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": true,
            "maxInputTokens": 1048576,
            "maxOutputTokens": 32000
        },
        {
            "id": "deepseek-ai/DeepSeek-V4-Pro",
            "name": "DeepSeek V4 Pro (Deep Reasoning)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": false,
            "maxInputTokens": 65536,
            "maxOutputTokens": 65536
        },
        {
            "id": "Qwen/Qwen3-Coder-480B-A35B-Instruct-Turbo",
            "name": "Qwen3 Coder 480B (Agent Mode)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": false,
            "maxInputTokens": 262144,
            "maxOutputTokens": 16000
        },
        {
            "id": "zai-org/GLM-5.3",
            "name": "GLM-5.3 (Long Horizon Agent)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": false,
            "maxInputTokens": 1048576,
            "maxOutputTokens": 128000
        },
        {
            "id": "zai-org/GLM-5.3-Flash",
            "name": "GLM-5.3 Flash (Multimodal Agent)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": true,
            "maxInputTokens": 1048576,
            "maxOutputTokens": 32000
        },
        {
            "id": "Qwen/Qwen3-30B-A3B",
            "name": "Qwen3 30B A3B (Tool Calling)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": false,
            "maxInputTokens": 131072,
            "maxOutputTokens": 16000
        },
        {
            "id": "moonshotai/Kimi-K2.7-Code",
            "name": "Kimi K2.7 Code (Coding Agent)",
            "url": "https://api.deepinfra.com/v1/openai/chat/completions",
            "toolCalling": true,
            "vision": false,
            "maxInputTokens": 131072,
            "maxOutputTokens": 16000
        }
    ]
}
```

---

*Documento generato il 14 ottobre 2026. Ultima verifica manuale consigliata: ogni 3 mesi.*
