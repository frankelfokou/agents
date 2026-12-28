---
id: 32
title: "nmcli: tre letture diverse del DNS, una sola giusta (device show / con show / resolvectl)"
status: actioned
type: open-source
skill: []
proposes_skill: []
target_file: ["~/.local/share/chezmoi/dot_local/bin/private_executable_dns-fallback"]
siblings_checked: "checked — registro famiglie (skill-families.md): nessuna skill coinvolta (tool utente, non skill; istanza-specifica, nessuna propagazione); same-target sibling obs 30 e 31 (sync-doctor: filtro RED e finestra temporale) esclusi: coprono la SEMANTICA del check git-sync, non la LETTURA della configurazione DNS; obs 24 (check pause Syncthing) escluso: altro sottosistema; nessuna famiglia di skill pertinente"
area: "lettura della configurazione DNS su Linux con NetworkManager"
date: 2026-12-27
session_context: "sync-doctor 2026-12-27: resa versionabile e persistente del fallback DNS; tre bug reali trovati sul tool durante la scrittura"
parked_until:
resolved: 2026-12-28
resolution: "Already applied by the 2026-12-27 session in ~/.local/share/chezmoi/dot_local/bin/private_executable_dns-fallback: linux_current_dns() dichiara e motiva le tre letture (device show, con show, resolvectl dns) e usa la lista effettiva del device; linux_apply() esegue nmcli con up dopo con modify; resolver_alive() verifica il primario con dig +time=2 +tries=1 prima di metterlo in testa; suite ./test/run_tests.sh 80/80 verdi. Nessun edit staged (weekly review 2026-12-28) | [review Linux 2026-12-28] already applied by the 2026-12-27 session in ~/.local/share/chezmoi/dot_local/bin/private_executable_dns-fallback (docstring 126-141 dichiara le tre letture; resolvectl dns <device> 153-162; con up 200-210; resolver_alive con dig +time=2 +tries=1 63-72, 177); dai dati dichiarati 14 casi di test verdi (weekly review)"
reference: "~/.local/share/chezmoi/dot_local/bin/private_executable_dns-fallback (tool) e test/test_dns_fallback.py (14 casi)"
commands_verified: "run nmcli -t -f IP4.DNS device show -> elenca i DNS di TUTTI i device, primo = 100.100.100.100 (Tailscale MagicDNS); run nmcli -g ipv4.dns con show <conn> -> solo i DNS ESPLICITI del profilo (il gateway da DHCP non compare); run resolvectl dns <device> -> lista EFFETTIVA (profilo + DHCP), quella da usare; run nmcli con modify + resolvectl dns -> il profilo cambia ma il device no, serve nmcli con up; run dig @192.0.2.1 github.com -> timed out, dig @10.104.165.56 -> 140.82.121.4 (distingue resolver vivo da morto); run suite chezmoi ./test/run_tests.sh -> 80/80 verdi"
next_actor:
use_evidence:
escalated:
---

**Issue:** NetworkManager offre almeno tre letture diverse della stessa configurazione DNS, e restituiscono cose diverse: (1) `nmcli -t -f IP4.DNS device show` elenca i DNS di TUTTI i device, non della connessione attiva — su una macchina con Tailscale il primo in elenco è `100.100.100.100` (MagicDNS), che risolve i nomi `~ts.net` e NON i nomi pubblici; usarlo per costruire il resolver primario mette in testa un resolver che non risponde alle domande che gli vengono fatte. (2) `nmcli -g ipv4.dns con show <conn>` dà solo i DNS espliciti del profilo: il resolver del gateway arriva da DHCP e non compare, quindi leggere solo quella list fa perdere il primario. (3) `resolvectl dns <device>` dà la lista EFFETTIVA (profilo + DHCP), che è quella da usare. A these si aggiunge un quarto: `nmcli con modify` cambia il PROFILO ma non la connessione attiva, quindi senza un `nmcli con up` successivo il resolver resta quello vecchio e la modifica sembra riuscita ma non ha effetto — lo strumento deve dirlo o farlo lui.

**Suggested improvement:** In un tool che legge o riscrive la configurazione DNS, dichiarare esplicitamente quale delle tre letture si usa e perché (device show = elenco di tutti i device, con show = profilo, resolvectl = effettiva), e verificare che il resolver letto sia quello che si intende modificare. Se il primario proviene da DHCP, va letto dalla lista effettiva del device, non dal profilo. Dopo ogni `con modify`, eseguire `con up` (o verificare la lista effettiva) per non lasciare profilo e device in disaccordo. Verificare che il resolver designato sia vivo (una query con timeout breve) prima di metterlo in testa: un resolver irraggiungibile in capo non è un backup, è un buco.

**Principle:** Un tool che legge una configurazione da un sistema con più fonti equivalenti deve dichiarare quale fonte usa e con quale criterio, e verificare che la lettura corrisponda a ciò che sta per modificare: la stessa informazione esposta da comandi diversi non è la stessa informazione, e l'ordine delle righe cambia quale resolver viene interrogato per primo.
