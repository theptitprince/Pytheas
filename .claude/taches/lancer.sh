#!/bin/bash
# ETDEL © 2026 — lance une tâche en claude -p : lancer.sh <nom> [agent] ; la tâche est .claude/taches/<nom>.md,
# le résultat (rapport, coût) va dans .claude/taches/journal/<nom>.json. PLAFOND=<USD> change le plafond de dépense.
nom="$1"
cd /d/CLAUDE_CODE/_SIMU || exit 1
[ -f ".claude/taches/$nom.md" ] || { echo "tâche inconnue : $nom"; exit 2; }
# La clé vient de la variable d'utilisateur de Windows, passée à ce seul processus : jamais affichée ni écrite.
ANTHROPIC_API_KEY="$(powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('ANTHROPIC_API_KEY','User')" | tr -d '\r\n')" \
  /c/Users/Etienne/.local/bin/claude.exe \
  -p "Lis le fichier .claude/taches/$nom.md et exécute cette tâche en entier, puis rends le rapport demandé." \
  ${2:+--agent "$2"} --permission-mode auto --model claude-fable-5-2 --max-budget-usd "${PLAFOND:-50}" \
  --name "$nom" --output-format json > ".claude/taches/journal/$nom.json" 2>&1
