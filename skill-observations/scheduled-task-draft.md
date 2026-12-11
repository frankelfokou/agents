Run schedulata della review delle osservazioni skill — modalità scheduled-autonomous.
Skill: task-observer (caricala come prima cosa).
Workspace: /home/frankel/.agents

Offline policy: primo atto = probe del workspace (ls). Se skill-observations/ non
c'è, termina con la sola riga "review skipped — workspace offline", nessun retry.
Se il probe fallisce per permessi o sandbox su un path esistente, termina con
"review skipped — workspace denied by the session sandbox; grant
/home/frankel/.agents nel task", sempre nessun retry.

Probe-then-invoke: il primo tool call è UN solo batch — ls del workspace +
invocazione della skill task-observer + bash
/home/frankel/.agents/skills/task-observer/scripts/skill-load.sh
/home/frankel/.agents task-observer — poi il Session Start Protocol della skill.

Started marker: all'arrivo all'apply (Step 5) scrivi "started <data> step5" in
/home/frankel/.agents/skill-observations/review-started.txt; "completed" alla chiusura.

Procedura, soglie di escalation e formati di stato: nella skill caricata, non qui.
