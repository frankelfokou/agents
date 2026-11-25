---
name: container-hardening
description: |
  Write or review a Dockerfile/Containerfile and its runtime flags: multi-stage
  builds, non-root user, pinned base images, no leaked secrets, smaller layers.
  Use when the user edits a Dockerfile, builds with podman or docker, or asks to
  harden or shrink an image.
---

# Container: costruire immagini difendibili

Un'immagine si giudica dal Dockerfile più i flag di esecuzione. Un container
sicuro in build e insicuro a runtime resta insicuro.

## Quando usarla

| Situazione                                                      | Usa questa skill            |
| --------------------------------------------------------------- | --------------------------- |
| Nuovo Dockerfile o Containerfile                                | sì                          |
| Revisione di un'immagine esistente o di un `podman build` lento | sì                          |
| Dubbi su utente, permessi, segreti nell'immagine                | sì                          |
| Debug di un build che fallisce                                  | no: servono i log del build |

## Procedura

1. Individua linguaggio, artefatto finale e cosa deve contenere l'immagine.
2. Riscrivi o correggi in multi-stage: build stage con toolchain, final stage
   minimale (distroless, alpine o scratch) con il solo artefatto.
3. Passa la checklist.
4. Verifica con un build reale e, se possibile, `hadolint`.
5. Riporta ogni rilievo con riga del Dockerfile e patch.

## Checklist

**Base**

- Immagine base per digest (`FROM image@sha256:...`) oppure tag di minor
  versione preciso. Mai `latest`.
- Base aggiornata: `podman build --pull`.

**Build**

- Multi-stage con `COPY --from=build` del solo artefatto.
- `COPY` di percorsi specifici, non `COPY . .` senza `.dockerignore`.
- Layer `RUN` combinati; pulizia delle cache nello stesso layer
  (`rm -rf /var/lib/apt/lists/*`, `--no-install-recommends`).
- Nessun `apt-get upgrade`, nessun `curl | sh`, nessun installer interattivo.
- Versioni dei pacchetti pinnate quando la riproducibilità conta.

**Segreti**

- Mai segreti in `ARG`, `ENV`, `COPY` o `RUN`. Gli `ARG` restano nella storia
  dell'immagine. Usa BuildKit `--mount=type=secret` o variabili a runtime.
- `.dockerignore` esclude `.git`, `.env`, chiavi, `node_modules`, artefatti.

**Runtime**

- `USER` numerico non-root nell'ultimo stage.
- `ENTRYPOINT` in forma exec (`["/bin/app"]`), non shell.
- Etichette OCI (`org.opencontainers.image.source`, `revision`, `version`).
- A runtime: `--read-only`, `--cap-drop ALL`, `--security-opt no-new-privileges`,
  filesystem temporaneo montato in `tmpfs`.
- Nessuna porta privilegiata: ascolta su porte > 1024.

## Comandi

```sh
hadolint Dockerfile
podman build --pull -t app:dev .
podman history --no-trunc app:dev
podman run --rm --read-only --cap-drop ALL --security-opt no-new-privileges app:dev
podman image inspect app:dev --format '{{.User}}'
```

## Cosa non fare

- Non aggiungere `USER root` per far passare un build: correggi i permessi.
- Non copiare l'intero contesto "tanto poi si esclude": il `.dockerignore` va
  scritto prima.
- Non usare `chmod 777` come soluzione.
- Non dichiarare l'immagine sicura senza aver verificato `User` e `history`.

## Criteri di verifica

- `hadolint` pulito, oppure ogni `ignore` motivato con un commento nel
  Dockerfile.
- L'immagine finale non contiene compilatori, cache o file di test.
- `podman image inspect ... {{.User}}` restituisce un utente non-root.
- `podman history` non mostra segreti.
