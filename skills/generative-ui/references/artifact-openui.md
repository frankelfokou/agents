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

## File dell'artefatto (4 file, stessa cartella)

`genui_page` li copia da solo (`index.html` con la spec in `#genui-spec`, `openui-bundle.min.js`,
`openui-styles.css`, `genui-client.js`). La pagina è servita con `CSP sandbox allow-scripts`
(origine opaca): carica solo file **relativi allo stesso artefatto**; le richieste cross-artifact
sono bloccate dal browser (ORB).

```html
<!doctype html>
<meta charset="utf-8">
<link rel="stylesheet" href="openui-styles.css">
<div id="root" style="padding:16px">OpenUI…</div>
<script id="genui-spec" type="text/plain">root = Card([])</script>
<script src="openui-bundle.min.js"></script>
<script src="genui-client.js"></script>
```

## Regole per il sorgente OpenUI Lang

- Solo OpenUI Lang: ogni riga `id = Espressione`, `root` è l'entry point.
- Componenti: `openuiChatLibrary` (84 componenti), come elencato in `openui-system-prompt.md`.
- Nessun HTML, nessun JavaScript, nessun import: il sorgente è dati.
