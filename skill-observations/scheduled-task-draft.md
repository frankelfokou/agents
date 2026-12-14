Run schedulata della review delle osservazioni skill — modalità scheduled-autonomous.
Skill: task-observer (caricala come prima cosa).
Workspace: $HOME/.agents di QUESTA macchina (il root pinnato nel blocco di
attivazione AGENTS.md: /home/frankel/.agents su Linux, /Users/frankel/.agents su
Mac — mai il path dell'altra macchina).

Offline policy: primo atto = probe del workspace (ls del root di questa
macchina). Se skill-observations/ non c'è, termina con la sola riga "review
skipped — workspace offline", nessun retry. Se il probe fallisce per permessi o
sandbox su un path esistente, termina con "review skipped — workspace denied by
the session sandbox; grant <il root di questa macchina> nel task", sempre
nessun retry.

Probe-then-invoke: il primo tool call è UN solo batch — ls del workspace +
invocazione della skill task-observer + bash
$HOME/.agents/skills/task-observer/scripts/skill-load.sh $HOME/.agents
task-observer — poi il Session Start Protocol della skill.

Started marker: all'arrivo all'apply (Step 5) scrivi "started <data> step5" in
$HOME/.agents/skill-observations/review-started.txt; "completed" alla chiusura.

Procedura, soglie di escalation e formati di stato: nella skill caricata, non qui.
