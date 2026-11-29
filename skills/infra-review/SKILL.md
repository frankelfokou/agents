---
name: infra-review
description: |
  Revisione di infrastruttura prima che produca effetti: Dockerfile/Containerfile
  e flag di runtime, manifest Kubernetes (plain YAML, Helm, Kustomize) e piani
  Terraform. Copre multi-stage, utente non-root, segreti, securityContext, probe,
  limiti, destroy e replace, IAM, esposizione di rete, cifratura. Usa questa
  skill quando l'utente modifica un Dockerfile, un Deployment, un chart o un
  modulo Terraform, quando incolla un `terraform plan`, o quando chiede se è
  sicuro applicare. La revisione è read-only: non applica nulla.
---

# infra-review — revisionare prima dell'applicazione

Tre superfici, una regola: **la revisione è read-only**. Non si esegue `apply`,
`build` distruttivo, `kubectl apply`, `delete`, `scale` o `rollout restart`
senza richiesta esplicita. Si legge, si misura, si riporta.

| Devi revisionare | Riferimento |
|---|---|
| un `Dockerfile`/`Containerfile`, un'immagine o i flag di esecuzione | [references/dockerfile.md](references/dockerfile.md) |
| un manifest Kubernetes, l'output di `helm template` o di `kustomize build` | [references/kubernetes.md](references/kubernetes.md) |
| un `terraform plan`, moduli, variabili, provider | [references/terraform.md](references/terraform.md) |

## Quando usarla

| Situazione | Usa questa skill |
|---|---|
| Nuovo Dockerfile, o revisione di un'immagine e del suo `run` | sì → dockerfile |
| Nuovo Deployment/StatefulSet/DaemonSet, chart, overlay Kustomize | sì → kubernetes |
| Revisione di un `terraform plan` prima dell'apply, import, `moved` | sì → terraform |
| Dubbi su utente, permessi, segreti, limiti, esposizione di rete | sì |
| Debug di un build che fallisce o di un pod che non parte | no: servono log ed eventi |
| Scrittura di un CRD, di un controller, o di codice applicativo | no: è sviluppo |

## Gravità dei rilievi

Ogni rilievo ha tre cose: **dove** (`file:riga`, nome risorsa o indirizzo
Terraform), **quanto è grave**, **la patch concreta**. Niente osservazioni
generiche.

| Gravità | Significato |
|---|---|
| `bloccante` | non si applica: dati a rischio, segreti esposti, privilegi eccessivi, `delete` di risorse stateful |
| `da correggere` | applicabile, ma lascia un difetto noto (probe mancanti, limiti assenti, tag mutabili) |
| `nit` | stile, etichette, ordine dei layer |

L'ordine di lettura è sempre lo stesso: **sicurezza → affidabilità → risorse →
operatività → supply chain**. Un problema di sicurezza rende irrilevante un
limite di CPU.

## Regole comuni

- Non dichiarare sicuro o corretto ciò che non hai potuto verificare (cluster
  assente, tool mancante): dillo esplicitamente.
- Non inventare valori per far passare un controllo: se manca il profilo reale,
  chiedilo o proponi un range motivato.
- Non correggere un difetto con un `chmod 777`, un `USER root`, un
  `resources` arbitrario o un override nel progetto: si corregge la causa.
- Mai segreti in chiaro in ciò che riporti: cita il campo, non il valore.

## Verifica

I comandi di verifica stanno nel riferimento di ogni superficie (`hadolint` e
`podman history`, `kubectl --dry-run=server` e `kubeconform`, `terraform
validate` e `show -json`). Una revisione è finita quando ogni rilievo ha una
patch proposta e i controlli eseguiti sono elencati con il loro esito.
