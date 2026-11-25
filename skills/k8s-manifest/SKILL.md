---
name: k8s-manifest
description: |
  Review or write Kubernetes manifests (plain YAML, Helm output, Kustomize)
  before anything is applied: securityContext, probes, resource limits, image
  pinning, availability. Use when the user edits a Deployment, StatefulSet,
  Service or Ingress, reviews a chart, or asks whether a manifest is safe to
  apply.
---

# Kubernetes manifest: revisione prima dell'apply

Un manifest si giudica con una validazione, non a occhio. Si valida in locale o
con `--dry-run`, e non si applica nulla senza richiesta esplicita.

## Quando usarla

| Situazione                                                         | Usa questa skill                           |
| ------------------------------------------------------------------ | ------------------------------------------ |
| Nuovo Deployment/StatefulSet/DaemonSet, o modifica a uno esistente | sì                                         |
| Output di `helm template` o `kustomize build` da revisionare       | sì                                         |
| Dubbio su sicurezza, probe o limiti di un workload                 | sì                                         |
| Debug di un pod che non parte                                      | no: servono log ed eventi, non il manifest |
| Scrittura di un CRD o di un controller                             | no: è sviluppo, non revisione              |

## Procedura

1. Individua tipo di workload, namespace e chi lo gestisce (Helm? Kustomize? Argo?).
2. Valida la struttura prima di leggere la semantica:
   - `kubectl apply --dry-run=server -f file.yaml` se il cluster è raggiungibile
     (verifica anche admission webhook e default applicati dal cluster);
   - altrimenti `kubectl apply --dry-run=client -f file.yaml`;
   - `kubeconform` se installato, per lo schema.
3. Passa la checklist nell'ordine: sicurezza, affidabilità, risorse, operatività,
   supply chain. L'ordine conta: un problema di sicurezza rende irrilevante un
   limite di CPU.
4. Riporta ogni rilievo con `file:riga`, gravità (`bloccante` / `da correggere` /
   `nit`) e la patch concreta. Niente osservazioni generiche.

## Checklist

**Sicurezza**

- `securityContext` a livello pod e container: `runAsNonRoot: true`,
  `runAsUser` diverso da 0, `allowPrivilegeEscalation: false`,
  `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`,
  `seccompProfile.type: RuntimeDefault`.
- `privileged`, `hostNetwork`, `hostPID`, `hostPath`: se presenti, chiedi la
  motivazione. Sono eccezioni, non default.
- Nessun segreto in chiaro in `env`, `envFrom` inline o ConfigMap. Usa
  riferimenti a Secret esistenti o ExternalSecret, e non stampare i valori.
- ServiceAccount dedicata, `automountServiceAccountToken: false` se il pod non
  parla con l'API server.

**Affidabilità**

- `readinessProbe` e `livenessProbe` presenti e su endpoint diversi quando
  possibile; `startupProbe` per avvii lenti.
- `replicas >= 2` per i servizi; con più repliche servono `PodDisruptionBudget`
  e anti-affinity o `topologySpreadConstraints`.
- `terminationGracePeriodSeconds` coerente con lo shutdown dell'app.

**Risorse**

- `requests` e `limits` sia CPU sia memoria. Senza `requests` lo scheduler non
  sa dove mettere il pod; senza `limits` un leak porta giù il nodo.
- Non inventare i valori: chiedi il profilo reale o proponi un range motivato.

**Operatività**

- `namespace` esplicito in `metadata`, non implicito nel contesto corrente.
- Label `app.kubernetes.io/name`, `instance`, `version`, `managed-by`.
- `Service` con porte nominate e selettore che corrisponde davvero alle label.
- `Ingress`: host esplicito, TLS, nessun wildcard non voluto.

**Supply chain**

- Immagine per digest o con tag immutabile; mai `:latest`.
- `imagePullSecrets` presente se il registry è privato.

## Comandi

```sh
kubectl apply --dry-run=server -f deploy.yaml
kubectl diff -f deploy.yaml
helm template release ./chart -n ns | kubeconform -strict -summary -kubernetes-version 1.31.0
```

## Cosa non fare

- Non eseguire `kubectl apply`, `delete`, `scale` o `rollout restart` senza una
  richiesta esplicita: la revisione è read-only.
- Non aggiungere `resources` arbitrari solo per far passare un limite.
- Non assumere che una CRD esista: verifica `kubectl api-resources` o la versione
  dichiarata dal chart.
- Non toccare `imagePullPolicy` senza capire se il tag è mutabile.

## Criteri di verifica

- Ogni rilievo ha un percorso file, una riga e una modifica proposta.
- Se non è stato possibile validare (cluster assente, tool mancante), va detto
  esplicitamente invece di dichiarare il manifest corretto.
