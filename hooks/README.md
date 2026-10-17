# Hooks

Script di automazione eseguiti in momenti definiti del flusso di lavoro dell'agente.

## Convenzioni di nome

- `pre-*.sh` — eseguito prima dell'azione indicata.
- `post-*.sh` — eseguito dopo l'azione indicata.

Esempi: `pre-commit.sh`, `post-edit.sh`, `pre-task.sh`.

## Regole

- Gli script devono essere idempotenti: eseguirli due volte non deve causare danni.
- Non devono modificare file fuori dal workspace senza conferma esplicita.
- Devono restituire codice di uscita `0` in caso di successo e diverso da `0` in caso di errore.
- Devono essere eseguibili (`chmod +x`).
