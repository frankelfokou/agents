---
name: cropping-immagini
description: Usare quando serve ritagliare una porzione di un'immagine e salvarla come nuovo file, mantenendo intatta l'immagine originale. Utile per estrarre riquadri specifici da schemi, diagrammi o screenshot.
---
# Cropping di immagini

Estrae una sottosezione rettangolare da un'immagine e la salva come nuovo file,
**senza modificare né eliminare l'immagine sorgente**.

## Regola fondamentale

L'immagine sorgente è **di sola lettura**: non va mai sovrascritta, spostata o
eliminata. Il risultato è sempre un file nuovo con nome distinto.

## Coordinate

Il ritaglio usa un rettangolo definito da:

- `x`, `y` — angolo superiore sinistro, in pixel, con origine in alto a sinistra;
- `width`, `height` — larghezza e altezza del ritaglio, in pixel.

## Metodo: script portabile

Lo script `crop.py` usa solo la libreria standard di Python per i PNG, quindi non
richiede installazioni. Per altri formati (JPEG, WEBP) usa Pillow se disponibile.

```bash
python3 crop.py <sorgente> <destinazione> --x <int> --y <int> --width <int> --height <int>
```

Esempio:

```bash
python3 crop.py fonti/schema.png fonti/schema-riquadro.png --x 80 --y 120 --width 600 --height 400
```

Lo script:

- legge la sorgente senza modificarla;
- verifica che il ritaglio resti dentro i bordi dell'immagine;
- rifiuta il caso in cui sorgente e destinazione coincidono;
- scrive un nuovo file PNG.

## Metodo alternativo: Pillow

Se Pillow è installato, è possibile usarlo direttamente per qualsiasi formato:

```python
from PIL import Image

with Image.open("fonti/schema.png") as img:
    # box = (left, upper, right, lower)
    img.crop((80, 120, 680, 520)).save("fonti/schema-riquadro.png")
```

## Dipendenze

- **PNG**: nessuna dipendenza. Lo script usa solo la libreria standard di Python.
- **JPEG, WEBP e altri formati**: richiede Pillow.

Se serve Pillow e non è installato, **chiedere il permesso all'utente** prima di
installarlo, indicando il comando:

```bash
python3 -m pip install Pillow
```

Se l'utente nega il permesso, convertire l'immagine in PNG oppure segnalare che il
ritaglio di quel formato non è eseguibile.

## Convenzione di denominazione

Usare un suffisso descrittivo che indichi il contenuto del riquadro:

- `schema.png` → `schema-riquadro-offloading.png`
- `dashboard.png` → `dashboard-pannello-latenza.png`

Evitare nomi generici come `crop1.png` o `nuovo.png`.

## Verifica

Dopo il ritaglio, controllare che:

- [ ] il file sorgente esiste ancora ed è invariato;
- [ ] il file di destinazione esiste;
- [ ] le dimensioni del ritaglio corrispondono a quelle richieste;
- [ ] il contenuto del riquadro è quello atteso.

Per verificare le dimensioni di un'immagine senza strumenti specifici di un sistema
operativo, usare Python:

```bash
python3 -c "
import struct
d = open('fonti/schema-riquadro.png','rb').read()
w, h = struct.unpack('>II', d[16:24])
print(f'{w}x{h}')
"
```

Per verificare che la sorgente sia invariata, confrontare l'hash prima e dopo:

```bash
md5sum "fonti/schema.png"    # Linux
md5 -q "fonti/schema.png"    # macOS
```

## Errori comuni

| Errore                                       | Causa                                         | Soluzione                                           |
| -------------------------------------------- | --------------------------------------------- | --------------------------------------------------- |
| `Il ritaglio esce dai bordi dell'immagine` | Offset o dimensioni fuori dai limiti          | Verificare le dimensioni reali della sorgente       |
| `sorgente e destinazione coincidono`       | Destinazione uguale alla sorgente             | Indicare un nome di file nuovo                      |
| `sorgente non trovata`                     | Percorso errato                               | Controllare il percorso del file                    |
| `per i formati non PNG serve Pillow`       | Formato diverso da PNG senza Pillow           | Installare Pillow o convertire in PNG               |
| Sorgente modificata                          | Ritaglio eseguito direttamente sulla sorgente | Usare sempre lo script, che scrive su un file nuovo |
