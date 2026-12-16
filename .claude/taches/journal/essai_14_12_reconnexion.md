<!-- ETDEL © 2026 — rapport : reconnexion des postes au serveur (séance d'essai du 14/12/2026), diagnostic et correction -->
# Reconnexion des postes : diagnostic et correction

Chantier `reconnexion` (branche `chantier/reconnexion`, depuis `main` 88677af). Retours d'ETDEL du 16/12/2026 : le Fairphone jamais reconnecté après la première fois ; ECDIS, radar et instruments à fermer et rouvrir après l'arrêt puis la relance d'un exercice.

## 1. Diagnostic (écrit avant la correction ; lignes de `main` 88677af)

**Le serveur n'a refusé aucun poste le 14/12** : aucune ligne « refusée » ; 45 sessions ouvertes, toutes acceptées. Aucune session n'est tombée à un arrêt ni à une relance d'exercice. Les postes étaient connectés, mais ne montraient plus rien, pour quatre raisons différentes.

| | Ce qui se passe | Cause | Vu au journal | Reproduit |
|---|---|---|---|---|
| A | Téléphone devenu « écran de cabine » pour toujours : grand numéro, « non attribué » | Bouton « Écran de cabine » de l'accueil, choix gardé (`Phileas/poste/accueil.gd:358`), repris à chaque lancement sans accueil (`Phileas/poste/poste.gd:518`), sans aucun moyen d'en sortir (`Phileas/poste/ecran_configuration.gd`). Pendant l'exercice l'instructeur ne peut pas le placer (`Pytheas/pytheas/serveur/reseau.py`, `_configurateur`) | 17:18:50 à 18:28 : sept ouvertures du Fairphone en `fenêtre ecran`, aucune « conduit » ; avant, `fenêtre conning` et « conduit » deux fois | par lecture du code et du journal |
| B | Après un changement de disposition de la cabine, ECDIS, radar et instruments passent au grand numéro et ne reçoivent plus rien de tout l'exercice suivant | Toute action de disposition prend en main les fenêtres libres de la cabine (`reseau.py`, `_configurateur` : `autre.ecran_libre = False`) ; leur écran est en mode configuration, elles perdent rôle et navire (`_lier_ecran`) ; une fois l'exercice lancé, la bascule en simulation est refusée | « disposer » avant les relances de 17:13, 17:14 et 17:18, suivies de la réouverture de tous les postes ; aucun avant celle de 17:05, où tous ont continué ; aucun « basculer » de la journée | oui |
| C | Après une coupure du réseau ou une veille de plus de 5 s, le poste se croit connecté et n'essaie plus rien | Le serveur coupe la session muette (`reseau.py`, `_expirer`) ; si cette fermeture se perd avec le Wi-Fi, le poste ne la voit jamais : `client_pytheas.gd`, `_suivre_session`, n'a aucun contrôle de vie, et un poste au repos n'écrit jamais en TCP | Fairphone expiré à 18:17:09 et 18:21:58, revenu seulement par réouverture (2 min et 6 min plus tard) ; le PC .106, lui, est revenu seul (18:00, 19:05) | oui |
| D | Après la relance, l'ECDIS n'a plus ni position ni vitesse | Règle écrite du § 6.5, pas une panne : tous les afficheurs repartent éteints, et un GP-170, DS-80, FE-700 ou FA-170 présent et éteint coupe son instrument pour toute la cabine (`Pytheas/pytheas/serveur/flux.py:343`) | Le portable .159 portait ces quatre appareils ; GP-170 rallumé à 18:59:39 puis 19:28:27, après la réouverture de l'ECDIS et de la tablette (18:58, 19:28) | oui : ECDIS sans position jusqu'au rallumage du GP-170 |

**Chemins de connexion.** ECDIS, radar, instruments et vues ont le même client (`Phileas/reseau/client_pytheas.gd`). Seule la vidéo du radar a sa voie à part (UDP 47302) ; elle suit l'exercice et a repris à chaque relance jouée.

**Ce qui marchait déjà** (rejoué sur `essai` et sur `manche`) : arrêt puis relance simples ; relance après échouage et trafic ajouté en direct ; serveur arrêté ou tué puis relancé, même navire.

**Deux autres défauts trouvés en chemin**
- E. Serveur relancé avec un navire d'un autre nom dans la même cabine : le poste revient mais attend l'ancien navire sans fin (`poste.gd`, `navire_automatique`). Reproduit.
- F. Téléphone tourné : 2484 × 1116 au lieu de 1116 × 2484 en fait un autre écran (écran 7 au lieu de 3 à 17:18:50), donc sans sa place (`Pytheas/pytheas/serveur/cabines.py`, `annoncer`).

**Non établi.** Les actions entre deux exercices ne sont dans aucun journal du serveur : le contenu des « disposer » d'ETDEL vient du seul journal du poste instructeur, sans la liste des écrans placés. Pour D, rien ne prouve que c'est bien l'absence de position qui a fait rouvrir l'ECDIS ; les heures concordent.
