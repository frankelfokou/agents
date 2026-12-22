# GATE.md — contratto unico del gate UI

Sorgente di verità per **soglie, selettore di superficie, eccezioni e formato del report**.
Il routing (quale skill per quale richiesta) **non è duplicato qui**: si legge in
`~/.agents/memory/MEMORY.md` (riga L1 «Orchestrazione UI») e nella tabella autoritativa
`~/.agents/SKILLS.md` §«UI e pagine pubbliche». Il processo di misura resta nelle singole skill
(`ui`, `hallmark`, `unslop`, `shadcn`, `visuals`, `dashboards`): qui stanno solo i valori.

## 1. Selettore di superficie

| Superficie | Owner (da leggere in `SKILLS.md`) | Regola attiva |
| --- | --- | --- |
| Nuova pagina pubblica / landing | `hallmark` | Floor 16 regole + 50 temi + `sloplint.mjs` |
| Redline di schermata esistente | `unslop` | audit → direzione → 8 passate |
| Nuovo progetto React/Next/Tailwind | `shadcn` | `components.json` + `ui-kit/DESIGN.md`; mai con `astryx`, mai tool interni |
| Tool interno / dashboard / tabella / form | `ui` / `dashboards` | `ui-kit/DESIGN.md` + `tokens/tokens.css` |
| Grafici e diagrammi | `visuals` / `mermaid` / `diagram-design` / `drawio` | `mmdcheck` + `theme.json` |

## 2. Gate statico condiviso (tutte le superfici)

Eseguito dalla radice del progetto, fuori da `ui/**` (4 controlli da `ui/SKILL.md` §Verifica):

```bash
rg -n '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsl\(' --glob '!ui/**' .   # 0 occorrenze
rg -n 'gradient' --glob '!ui/**' .                            # 0 occorrenze
rg -n 'box-shadow' --glob '!ui/**' .                          # 0 (solo anello di focus)
rg -n 'transition:\s*all' --glob '!ui/**' .                    # 0 occorrenze
```

Il plugin `ui-gate` esegue questi 4 check + `mmdcheck` sui soli file UI toccati e segnala le
violazioni nel contesto della sessione; **non veta**. Il gate obbligatorio è quello dello step
`GATE` del command `/ui-flow`.

## 3. Gate per superficie (obbligatorio prima della consegna)

| Superficie | Tool | Misura | Soglia |
| --- | --- | --- | --- |
| Pubblica / landing | `node ~/.agents/skills/hallmark/scripts/sloplint.mjs <file> --render` (o `--url` con dev server) | FAIL, REFLEX, FINISH | 0 FAIL; REFLEX solo con waiver; `--render`: 5 screenshot (Linux con `CHROME_PATH`, Mac con Chrome standard) |
| Tool interno / dashboard | snippet JS di `~/.agents/skills/ui/references/review.md` via browser | coppie sotto soglia in **entrambi** i temi | 0 sotto 4.5:1 (testo normale), 0 sotto 3:1 (≥18px / grassetto / bordi controlli, WCAG 1.4.11) |
| Tool interno / dashboard | conteggio righe di tabella a 1280×800 | righe visibili con header | ≥12 |
| Redline esistente | `node ~/.agents/skills/unslop/scripts/snapshot.mjs <file> <out.html>` (richiede `playwright` + Chromium, **non installati**: se assenti il check è saltato e dichiarato) | exit code | 0 |
| Diagrammi | `~/.agents/skills/visuals/mmdcheck <file.mmd>` | errori fill / `\n` / contrasto | 0 |

## 4. Risoluzione dei due conflitti noti

| Conflitto | Regola di `hallmark` | Regola di `ui-kit` | Risoluzione canonica |
| --- | --- | --- | --- |
| etichette maiuscole | vieta tracked-caps e small-caps ovunque | header colonne 11px uppercase (`DESIGN.md:41`) | uppercase ammesso **solo** su header di colonna di tabella (≤2 parole, `letter-spacing: 0`); mai tracked-caps o small-caps altrove |
| quantità di testo | ~80 parole per schermata | ≥12 righe di tabella a 1280×800 (`DESIGN.md:47`) | selettore di superficie: landing → `hallmark`, dashboard/tabella → `ui-kit`; cambia la regola attiva, non è un override |

## 5. Waiver e formato del report

Waiver in stile `hallmark` REFLEX, ammesso **solo** per REFLEX/FINISH e per i 2 conflitti della
tabella §4: `campo | valore misurato | motivo | superficie`. **Mai** waiver per contrasto,
overflow orizzontale o FAIL del Floor: sono blocchi non waivabili.

Prima della consegna il command `/ui-flow` produce un `GATE-REPORT` con: superficie e owner,
ogni check eseguito con comando + valore misurato + esito (`PASS`/`FAIL`/`WAIVED`), eventuali
waiver motivati e verdetto finale. Senza `GATE-REPORT` con verdetto `PASS`, la consegna non è
completa.
