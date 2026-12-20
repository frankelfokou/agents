# Artefatti OpenUI Lang

Una pagina interattiva è un artefatto OpenCode che rende il proprio sorgente `spec.openui`
con il bundle OpenUI condiviso. Nessun gateway, nessuna API key.

## Sequenza

1. `artifact_create` — solo lo stub (file `index.html` qui sotto). L'artefatto esiste subito e la pagina è apribile.
2. Scrivi il sorgente OpenUI Lang (sintassi in `openui-system-prompt.md`).
3. `artifact_update` con **entrambi** i file: `index.html` (stub) e `spec.openui` (il sorgente).

`artifact_update` sostituisce la mappa dei file: il file non ripetuto sparisce.

Se la pagina è già aperta, si aggiorna in streaming durante il passo 3; alla chiusura del
tool rilegge il contenuto persistito. Alla prima apertura mostra direttamente lo stato finale.

## Stub `index.html` (7 righe)

```html
<!doctype html>
<meta charset="utf-8">
<link rel="stylesheet" href="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/openui-styles.css">
<div id="root" style="padding:16px">OpenUI…</div>
<script src="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/openui-bundle.min.js"></script>
<script type="module" src="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/genui-client.js"></script>
```

`art_294ab0bc3001uO6ABf17AATCo8` è l'id dell'artefatto runtime, creato da `tools/bootstrap-runtime-artifact.mjs`.

## Regole per `spec.openui`

- Solo OpenUI Lang: ogni riga `id = Espressione`, `root` è l'entry point.
- Componenti: `openuiChatLibrary` (84 componenti), come elencato in `openui-system-prompt.md`.
- Nessun HTML, nessun JavaScript, nessun import: il sorgente è dati.
