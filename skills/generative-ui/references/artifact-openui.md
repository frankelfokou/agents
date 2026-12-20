# Artefatti OpenUI Lang

Una pagina interattiva è un artefatto OpenCode che rende il proprio sorgente OpenUI Lang
con il bundle OpenUI condiviso. Nessun gateway, nessuna API key.

## Sequenza

1. Chiama il tool `genui_page` con `title` e `spec` (il sorgente OpenUI Lang, sintassi in
   `openui-system-prompt.md`): crea l'artefatto con la spec incorporata e restituisce l'URL.
2. La pagina è servita in sandbox (`sandbox allow-scripts`, origine opaca): non può chiamare
   l'API né ricevere stream. Mostra la spec incorporata all'apertura; per cambiarla si crea o
   aggiorna il file (un nuovo `genui_page` o `artifact_update` con `index.html`).

Se i tool artefatto nativi (`artifact_create`/`artifact_update`) sono disponibili, il passo 1 si può fare
con `artifact_create` e il template qui sotto.
Per un aggiornamento manuale servono entrambi i file: `index.html` (con la spec incorporata in `#genui-spec`) e `spec.openui` (l fonte leggibile).

## Stub `index.html` (7 righe, generato da `genui_page`)

```html
<!doctype html>
<meta charset="utf-8">
<link rel="stylesheet" href="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/openui-styles.css">
<div id="root" style="padding:16px">OpenUI…</div>
<script src="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/openui-bundle.min.js"></script>
<script type="module" src="/api/experimental/artifacts/art_294ab0bc3001uO6ABf17AATCo8/view/genui-client.js"></script>
```

`art_294ab0bc3001uO6ABf17AATCo8` è l'id dell'artefatto runtime, creato da `tools/bootstrap-runtime-artifact.mjs`.

## Regole per il sorgente OpenUI Lang

- Solo OpenUI Lang: ogni riga `id = Espressione`, `root` è l'entry point.
- Componenti: `openuiChatLibrary` (84 componenti), come elencato in `openui-system-prompt.md`.
- Nessun HTML, nessun JavaScript, nessun import: il sorgente è dati.
