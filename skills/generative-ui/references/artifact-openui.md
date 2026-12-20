# Artefatti OpenUI Lang

Una pagina interattiva è un artefatto OpenCode che rende il proprio sorgente OpenUI Lang
con il bundle OpenUI condiviso. Nessun gateway, nessuna API key.

## Sequenza

1. Chiama il tool `genui_page` con un titolo: crea l'artefatto (stub `index.html`, legato alla sessione) e
   restituisce l'URL della pagina.
2. Scrivi nella risposta un blocco ```` ```openui ```` con il sorgente OpenUI Lang (sintassi in
   `openui-system-prompt.md`): se la pagina è aperta, si aggiorna in streaming mentre il blocco arriva;
   a fine turno rilegge lo stato finale dal messaggio.
3. Se la pagina deve restare senza dipendere dalla sessione, `artifact_update` con i file `index.html`
   (stub qui sotto) e `spec.openui` (il sorgente), quando il tool artefatto è disponibile.

Se i tool artefatto nativi (`artifact_create`/`artifact_update`) sono disponibili, il passo 1 si può fare
con `artifact_create` e lo stub qui sotto al posto di `genui_page`.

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
