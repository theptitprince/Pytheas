<!-- ETDEL © 2026 — tâche : trafic, vérification d'ensemble (relevé des défauts et des gênes d'emploi, aucune correction) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le et continue. **Aucune correction** : tu ne modifies aucun fichier suivi par git, tu ne commites rien, tu n'ouvres aucune fenêtre sur l'écran.

Lis `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/50_postes.md` les § 9 (trafic), 10.1, 10.2 (page « Trafic et routes ») et l'« À faire » 0.31.0 (remarque d'ETDEL du 16/11/2026 « Trafic : vérification d'ensemble », et la ligne « Trafic : création et placement à revalider »).

## Besoin (ETDEL, 16/11/2026)
Le trafic est « plutôt bogué ou difficile à utiliser ». Toute la page « Trafic et routes » du poste instructeur et le comportement des navires de trafic sont à éprouver en vrai ; défauts et gênes d'emploi **listés et montrés à ETDEL avant toute correction**. Premier cas relevé par lui : donner une vitesse de zéro à un navire de trafic est presque impossible, et le laisser à quai à vitesse nulle l'est quasiment.

## Ce que je te demande
Éprouve en vrai, hors écran, avec le poste instructeur et le serveur de `main` (`D:\CLAUDE_CODE\_SIMU\Phileas` et `D:\CLAUDE_CODE\_SIMU\Pytheas`, en lecture seule ; ne lance rien depuis `chantiers\`, d'autres agents y écrivent). Façon de faire : celle des essais réels d'aujourd'hui, décrite dans `.claude\taches\journal\configurateur_radar_ecdis.md` et `exercice_sans_cabine_phileas.md` (serveur en `--preparation`, ports 47930 et suivants, `--enregistrements` et clé dans un dossier temporaire, `APPDATA` et `LOCALAPPDATA` redirigés, poste lancé par un script pilote hors dépôt via `--script` en appelant l'exe de Godot directement, `--position -6000,-6000 --audio-driver Dummy`, `--quitter-apres`, serveur arrêté par son PID seulement, jamais `Pytheas\enregistrements` ni aucun programme d'ETDEL). Zones : `essai`, puis `le_havre` ou `port_2000` pour le navire à quai.

Passe par les vraies fonctions de la page (celles que les boutons et les champs appellent), en préparation puis exercice en cours :
1. Créer un navire de trafic, le placer, régler cap, vitesse, statut, livrée ; le retirer.
2. **Vitesse nulle** : saisir 0 dans chaque champ de vitesse qui existe (navire, point de route) ; navire sans route à vitesse nulle ; navire posé le long d'un quai à vitesse nulle (préparation, enregistrement, rechargement, lancement, dix minutes d'exercice) : ce qui est refusé, ce qui est modifié en silence, ce qui bouge alors que cela ne devrait pas. Trouve la cause dans le code (poste et serveur), fichier et ligne.
3. Routes : créer, ajouter, déplacer et supprimer des points, vitesse par tronçon, route fermée ou non, point refusé (à terre, hors zone), mode armé et sa sortie, route d'un navire en cours d'exercice.
4. Comportement en exercice : suivi de route, virages, arrivée au dernier point, arrêt, échouage, contact avec un ouvrage ou un autre navire, accélération ×20, pause ; AIS et feux du navire de trafic vus d'une cabine si c'est simple à lancer.
5. Enregistrer et recharger un scénario avec trafic et routes : ce qui revient, ce qui se perd.
6. Tout ce qui gêne un instructeur : libellés, ordre des gestes, erreurs sans motif, état qui ne se voit pas, navire invalide qui bloque.

Pour chaque constat : ce que tu as fait, ce que tu attendais, ce qui s'est passé, la preuve (capture dans `D:\CLAUDE_CODE\_SIMU\captures\trafic\`, ligne du journal du serveur ou valeur lue), la cause si tu l'as trouvée (fichier et ligne), et sa nature : **défaut** (ne fait pas ce que disent les consignes), **gêne d'emploi**, ou **question pour ETDEL** (le comportement voulu n'est pas écrit). N'invente pas de comportement nautique voulu : ce qui revient à ETDEL se pose en question. Aucune correction proposée en détail : une ligne par piste, au plus.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_verification.md` : la liste numérotée, les défauts d'abord, par gravité pour un exercice ; ce qui n'a pas pu être éprouvé ; PID lancés et arrêtés ; références à la fin. Ta réponse finale reprend la liste en court.
