# Anti-pattern: i segnali del "generato da AI"

Catalogo diagnostico. Non è una lista di gusti: ognuno di questi elementi è un
indizio che nessuno ha preso una decisione, e che l'interfaccia è la media
statistica di migliaia di landing page.

| Segnale | Perché si riconosce | Cosa fare invece |
|---|---|---|
| Gradiente viola/indaco su hero o bottone | è il default di ogni prompt "modern UI" | superfici piatte, azione in inchiostro |
| Card con `border-radius: 16px` + ombra morbida | il contenitore più generico possibile | pannello con bordo 1px, radius 4px |
| Vetro smerigliato / `backdrop-filter` | decorazione senza funzione | sfondo pieno, bordo |
| Emoji al posto delle icone (🚀 ✅ ⚙️) | nessuno ha scelto un set di icone | sprite SVG, 16px, `currentColor` |
| Testo 16-18px e padding 24-32px ovunque | pensato per una pagina marketing, non per un pannello | 13-14px, padding 8-12px |
| Tre pesi di grigio scollegati dal ruolo | palette inventata al momento | `--color-text`, `-muted`, `-faint` |
| Bottone primario blu brillante `#2563eb` | è il blu di shadcn e di mille template | inchiostro, il blu resta per "info" |
| Stato solo colore (pallino verde/rosso) | illeggibile per chi non distingue i colori | badge con testo: "sano", "degradato" |
| Ombra su ogni livello di annidamento | gerarchia finta, non c'è profondità reale | bordo hairline, un solo livello |
| Icone 24px in ogni titolo di sezione | riempimento decorativo | icone dove servono a distinguere un'azione |
| Centratura del contenuto in `max-width: 720px` | layout da blog, non da tabella | tabella a tutta larghezza utile |
| Skeleton loader su dati che arrivano in 40ms | teatralità | testo "caricamento" o nulla |
| Animazione `transition: all .3s` su tutto | nessuna scelta su cosa animare | `--duration-fast` su colore e bordo |
| Hero con titolo 48px e sottotitolo | non c'è niente da vendere | titolo 20px e subito i dati |
| Placeholder "e.g. Enter your name" come etichetta | il contesto sparisce dopo il primo carattere | `<label>` sempre visibile |
| Spinner a schermo intero per un filtro | blocca il lavoro | disabilita il solo controllo |

## La prova del nove

Togli il colore e guarda la pagina in bianco e nero:

- se non capisci più cosa è cliccabile, l'affordance era solo cromatica;
- se non distingui la gerarchia, era tutta della stessa dimensione;
- se non capisci dove sei, manca un titolo o un breadcrumb.

Poi confronta la densità con uno strumento che usi davvero (Grafana, la console
AWS, `htop`, GitHub Actions): se la tua pagina mostra meno informazioni per
schermata, è troppo grande.
