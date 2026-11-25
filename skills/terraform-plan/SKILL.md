---
name: terraform-plan
description: |
  Read a Terraform plan and decide whether an apply is safe: destroys and
  replacements, IAM widening, network exposure, stateful resources, encryption.
  Use when the user pastes plan output or asks for a review before
  `terraform apply`.
---

# Terraform plan: leggere prima di applicare

Il piano è la fonte di verità, non la configurazione. Si giudica l'output di
`terraform plan`, riga per riga, e non si esegue mai `apply`.

## Quando usarla

| Situazione                                        | Usa questa skill                |
| ------------------------------------------------- | ------------------------------- |
| Revisione di un `terraform plan` prima dell'apply | sì                              |
| Modifica a moduli, variabili o provider           | sì, prima di proporre il codice |
| Import o refactor con `moved` block               | sì                              |
| Errore di sintassi o di init                      | no: è debugging del tool        |

## Procedura

1. Se hai il piano in formato binario, leggilo in JSON: è l'unico modo per
   classificare con certezza create, update, replace e delete.
2. Classifica ogni risorsa: `create`, `update in-place`, `replace`, `delete`.
   Un `replace` è un delete seguito da un create: trattalo come un delete.
3. Applica il semaforo qui sotto, partendo dal rosso.
4. Riporta: indirizzo della risorsa, azione, motivo, cosa fare.
5. Se il piano non è disponibile, chiedi l'output completo o il comando per
   generarlo: non dedurre il piano dal codice.

## Semaforo

**Rosso — fermarsi e chiedere**

- `delete` o `replace` di risorse con stato: database, bucket, volumi, code,
  chiavi KMS, zone DNS, secret.
- `forces replacement` su qualcosa che contiene dati o ha un nome immutabile.
- IAM: `Action: "*"`, `Resource: "*"`, `iam:PassRole`, trust policy con
  `Principal: "*"`.
- Rete: `0.0.0.0/0` su porte amministrative o database, bucket o snapshot
  pubblici, IP pubblico non voluto.
- `deletion_protection` o `prevent_destroy` rimossi, backup con retention 0,
  cifratura disattivata.
- Cambio di provider o di versione del provider nello stesso piano di una
  modifica funzionale: separa i due apply.

**Giallo — verificare con attenzione**

- `replace` di risorse stateless con downtime previsto.
- Cambio di `count` o `for_each` che sposta indici senza `moved`.
- Modifica a security group che allarga il perimetro.
- Cambio di `lifecycle` o di `depends_on` che altera l'ordine di creazione.

**Verde — procedere**

- Solo create additive, update in-place di metadati o tag, nessuna risorsa
  stateful coinvolta.

## Comandi

```sh
terraform validate
terraform fmt -check -recursive
terraform plan -out=tf.plan
terraform show -json tf.plan | jq -r '.resource_changes[] | "\(.change.actions|join("+"))\t\(.address)"'
terraform show -json tf.plan | jq '[.resource_changes[] | select(.change.actions|index("delete") or index("delete"))] | length'
```

## Cosa non fare

- Mai `terraform apply`, nemmeno con `-auto-approve`: la decisione è dell'utente.
- Mai `terraform state rm`, `import` o `taint` senza richiesta esplicita.
- Mai assumere che un `replace` sia innocuo perché la risorsa "si ricrea".
- Mai ignorare un diff di provider: può cambiare il comportamento di ogni
  risorsa del modulo.

## Criteri di verifica

- Il conteggio di create/update/replace/delete riportato coincide con il piano.
- Ogni rosso ha una spiegazione del rischio e un'alternativa (es. `moved`,
  `create_before_destroy`, import).
- Se il piano è troppo grande per essere letto, si filtra per modulo o si chiede
  un piano ristretto tramite `-target`, dichiarando che è parziale.
