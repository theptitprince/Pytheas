<!-- ETDEL © 2026 — tâche : essais réels des cas du trafic jamais éprouvés (relevé, aucune correction) -->
Tu tournes sans personne pour te répondre. Relevé seulement : aucun fichier suivi par git modifié. Écriture permise : ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_non_eprouves.md`, captures dans `D:\CLAUDE_CODE\_SIMU\captures\trafic\non_eprouves\`, ton scratchpad. Compte rendu court.

Même méthode, même hygiène que `journal\trafic_controle.md` (pilotes `--script`, vrai poste instructeur Godot) : serveur depuis `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur` (`.venv\Scripts\python.exe -m pytheas.serveur …`, jamais `python` nu ; `pytheas.__file__` dans la copie), poste depuis `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur_phileas` ; ports 47970/47971 ; `--enregistrements`, `APPDATA`, `LOCALAPPDATA` au scratchpad dès le `--import` ; fenêtres hors écran ; un seul Godot ; PID arrêtés et notés.

Lis `docs\50_postes.md` § 9 et § 10.2 pour l'attendu de chaque cas.

Dans cet ordre :
1. **Libérer un navire figé** : un navire de trafic figé (échouage loin des quais sur la zone `essai`, ou abordage), puis « Libérer » au poste : attendu § 10.2 (statut, marques, reprise du mouvement ou dégagement).
2. **Route refusée en direct** : exercice en cours, route avec un point hors zone ou à terre appliquée à un navire : refus, motif durable sous l'éditeur, ancienne route gardée, navire intact.
3. **Navire de pêche** : ajout d'un chalutier (ou autre pêche du catalogue) en préparation et en cours : feux de pêche (jour/nuit), statut, comportement sur route ; ajout refusé sans feux de pêche si le modèle n'en a pas (déjà vu conforme le 17/11, à revoir une fois).
Ne fais pas : marée à quai, vent fort à quai (ils attendent un correctif du fond au pied des quais).

Pour chaque cas : fait, attendu (avec le § cité), obtenu, preuve. Dis ce que tu ne peux pas jouer sans un humain (vrai pointeur, jugement visuel). PID ; non vérifié ; Références.
