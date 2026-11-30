---
name: skill-doctor
description: |
  Misura quanto costano le skill di opencode e quante volte sono state usate
  davvero. Legge descrizioni e permessi e interroga il database delle sessioni.
  Usala quando l'utente chiede quali skill pesano, quali non usa, o di potarle.
---

# Skill doctor

Le skill non costano quando le carichi, costano quando le **annunci**. A ogni
step del modello opencode invia ID, nome e descrizione di ogni skill visibile:
il conto si paga per step, in ogni sessione e in ogni subagent, anche se la
skill non viene mai aperta. Questo strumento misura quel costo e lo confronta
con le chiamate reali al tool `skill` registrate nel database delle sessioni.

## Comando

```bash
~/.agents/skills/skill-doctor/skill-doctor            # report markdown
~/.agents/skills/skill-doctor/skill-doctor --json      # dati grezzi
~/.agents/skills/skill-doctor/skill-doctor --agent planner --days 30
```

Opzioni: `--agent` (agente di cui calcolare la visibilità, default `builder`),
`--days` (limita l'uso), `--db`, `--config`, `--agents`, `--cwd`.

## Come si legge il report

| Colonna | Significato |
|---|---|
| `B` / `~tok` | byte della description e stima dei token (4 B/token, grossolana) |
| `chiamate` / `sessioni` | quante volte il tool `skill` ha caricato quella skill, e in quante sessioni |
| `ultimo uso` | data dell'ultima chiamata, vuota se mai usata |
| `stato` | `in uso`, `mai usata`, `costo 0` per deny o `autoinvoke: false`, `non annunciata` senza description |

Il totale in testa è la cifra che conta: byte annunciati × numero di step.

## Le due leve, e la differenza

| Leva | Effetto | Quando |
|---|---|---|
| `metadata.opencode/autoinvoke: false` nel `SKILL.md` | esce dalla lista del modello, resta caricabile per ID (`@skill-id`) | skill utile ma rara; è la scelta portabile fra macchine |
| `{ "action": "skill", "resource": "<id>", "effect": "deny" }` in `opencode.json` o nell'agente | esce dalla lista **e** il caricamento viene rifiutato | skill che non vuoi proprio raggiungibile |

Le regole di permesso si applicano in ordine e **vince l'ultima**: un `deny` va
dopo gli `allow`, altrimenti viene scavalcato. `~/.agents/skills` è condivisa
fra le macchine via git, quindi la scelta fatta lì vale ovunque; un `deny` in
`opencode.json` vale solo sulla macchina.

## Limiti

- Le skill integrate in opencode non sono enumerate: il report copre le
  sorgenti su disco (`~/.claude/skills`, `~/.agents/skills`,
  `~/.config/opencode/skills`, `.opencode/skills` di progetto).
- La stima dei token è a 4 byte per token: serve a ordinare, non a fatturare.
- L'uso viene dal database locale (`~/.local/share/opencode/opencode.db`): su
  una macchina nuova il conteggio riparte da zero. Una skill "mai usata" su
  una sola macchina non è una prova, su due sì.
- Una skill caricata via `@skill-id` compare come chiamata al tool, quindi
  viene contata.
