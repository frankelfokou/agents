---
name: ui-review
description: |
  Rivede una pagina già costruita e ne misura la qualità: contrasto reale di
  ogni testo sul suo sfondo (tema chiaro e scuro), densità della tabella,
  pattern vietati nel CSS. Usa questa skill quando l'utente chiede "è
  leggibile?", "controlla questa pagina", "funziona anche in tema chiaro?",
  prima di consegnare una UI, o dopo un cambio di palette o di framework.
  Non serve per progettare: per quello c'è ui-internal.
---

# ui-review — verificare una pagina, non progettarla

La revisione si fa **misurando**, non guardando. Un contrasto "a occhio" al
90% è sbagliato, e il tema chiaro è quello che nessuno apre mai.

## Quando usarla

| Situazione | Usa questa skill |
|---|---|
| Prima di dire che una UI è finita | sì |
| Dopo un cambio di palette, brand o framework | sì |
| L'utente segnala testo illeggibile o sfondo non uniforme | sì |
| Serve progettare, scegliere una base, brandizzare | no → `ui-internal`, `ui-brand` |

## 1. Contrasto e canvas (runtime)

Apri la pagina con il browser in-app e incolla questo in `evaluate`. Misura
tutti i testi, in entrambi i temi, e il colore del canvas.

```js
const doc = document;
// 1. transizioni spente: altrimenti si legge il colore a metà animazione
const st = doc.createElement('style');
st.textContent = '*,*::before,*::after{transition:none!important;animation:none!important}';
doc.head.append(st);
const nums = c => (c.match(/[\d.]+/g) ?? []).map(Number);
const lum = ([r,g,b]) => { const k = v => { v/=255; return v<=0.03928 ? v/12.92 : ((v+0.055)/1.055)**2.4; }; return 0.2126*k(r)+0.7152*k(g)+0.0722*k(b); };
const ratio = (a,b) => { const la=lum(a), lb=lum(b), hi=Math.max(la,lb), lo=Math.min(la,lb); return (hi+0.05)/(lo+0.05); };
const bgOf = el => { let n = el; while (n && n !== doc.documentElement) { const v = nums(getComputedStyle(n).backgroundColor); if (v[3] === undefined || v[3] > 0.5) return v.slice(0,3); n = n.parentElement; } return nums(getComputedStyle(doc.body).backgroundColor).slice(0,3); };
const sel = 'h1, h2, h3, p, td, th, label, a, button, code, pre, .ui-badge, .ui-muted';
const out = [];
for (const tema of ['light','dark']) {
  doc.documentElement.setAttribute('data-theme', tema);
  const fail = [];
  for (const el of doc.querySelectorAll(sel)) {
    const cs = getComputedStyle(el);
    const r = ratio(nums(cs.color).slice(0,3), bgOf(el));
    const soglia = parseFloat(cs.fontSize) >= 18 ? 3 : 4.5;
    if (r < soglia) fail.push(`${tema}: ${el.tagName.toLowerCase()}${el.className ? '.'+String(el.className).split(' ')[0] : ''} "${(el.textContent||'').trim().slice(0,16)}" ${r.toFixed(2)} < ${soglia}`);
  }
  out.push(...fail);
}
const tok = getComputedStyle(doc.documentElement).getPropertyValue('--color-bg').trim();
const canvas = `${getComputedStyle(doc.documentElement).backgroundColor} / ${getComputedStyle(doc.body).backgroundColor} (token ${tok})`;
return { problemi: out, canvas };
```

Soglie: **4.5:1** per il testo normale, **3:1** per testo ≥ 18px o grassetto, e per
i bordi dei controlli (WCAG 1.4.11).

Se l'output viene troncato dal client, scrivi il risultato in un `<div>` fisso
nella pagina e fai uno screenshot: è il metodo che funziona sempre.

## 2. Densità (runtime)

```js
const righe = [...document.querySelectorAll('tbody tr')].filter(r => {
  const b = r.getBoundingClientRect();
  return b.top >= 0 && b.bottom <= 800;
});
return { righeVisibiliIn800px: righe.length };
```

Attesa minima per un pannello operativo: **12 righe** a 1280×800 con l'header.
Sotto le 8, il padding è da landing page (vedi `ui-internal`, regola 5).

## 3. Pattern vietati (statico)

Sulla radice del progetto, fuori dalle cartelle del kit:

```bash
rg -n '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsl\(' --glob '!ui/**' .   # deve essere vuoto
rg -n 'gradient' --glob '!ui/**' .                            # deve essere vuoto
rg -n 'box-shadow' --glob '!ui/**' .                          # solo l'anello di focus
rg -n 'transition:\s*all' --glob '!ui/**' .                    # deve essere vuoto
```

## 4. Sfondo uniforme

Il canvas è di `<html>`, non di `body`: se un framework dipinge `html` di
bianco, sotto il contenuto resta una striscia chiara. Controlla che
`--color-bg` compaia su entrambi e che scorrendo in fondo non cambi colore.

## Cosa riportare

Un elenco, non un giudizio: coppie sotto soglia (con colore e rapporto), righe
visibili, file con valori letterali. Se un problema è nel kit (`base.css`,
token), si corregge **nel kit** e si rigenera con `demo.py`, non con un override
nel progetto: la correzione deve valere per tutti i progetti futuri.

## Due trappole che producono falsi allarmi

1. **Transizioni**: `.ui-btn` anima `background` in 150 ms. Misurando subito
   dopo un cambio tema si legge un colore a metà strada e si segnalano
   contrasti inesistenti. Disattiva sempre le transizioni prima di misurare.
2. **Fogli in caricamento**: ricaricando i CSS con un cache-bust, `getComputedStyle`
   risponde con valori misti finché il foglio non è applicato. Attendi l'evento
   `load` di ogni `<link>`, non un `setTimeout` a caso.

Entrambe mi hanno prodotto 180 falsi positivi in una sessione reale: se il
risultato è "tutto rotto all'improvviso", il difetto è nel metodo di misura.
