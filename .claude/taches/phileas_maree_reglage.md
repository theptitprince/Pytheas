Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `instructeur` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\instructeur.md`). Copie de Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\maree_reglage_phileas`, branche `chantier/maree_reglage` (partie de `main`).

## But
Décision d'ETDEL (22/11/2026) : au poste instructeur, régler la marée du monde **avant et pendant l'exercice** : coefficient, port de référence et heure de la PM de ce port. Corriger en même temps deux défauts vus sur les captures `D:\CLAUDE_CODE\_SIMU\captures\maree_instructeur\` (lis `.claude\taches\journal\phileas_maree_captures_instructeur.md`) :
- la courbe s'ouvre sur « PK 364,775 : Balise A » ;
- le panneau d'environnement est plus haut que la fenêtre, et la courbe est coupée sans défilement.

## Protocole (figé ; le serveur est codé en même temps par l'agent `environnement`)
Message `environnement` envoyé par l'instructeur, avec un objet facultatif `maree` au niveau du message (pas dans les réglages de vent et de courant) :
```
"maree": {"coefficient": 95, "port": "Le Havre", "pm_h": 10.5}
```
- `coefficient` : entier de 20 à 120.
- `port` : nom exact d'un port. Ne propose que les ports déjà publiés dans le message `marees`.
- `pm_h` : heure UTC de la PM, en heures décimales de 0 inclus à 24 exclu. Les heures du poste sont en UTC.
- Le serveur peut refuser, par exemple en marée fixe ou pour un port inconnu ; affiche alors le motif comme pour un autre réglage refusé.
- Après un réglage accepté, le serveur renvoie `champs` (coefficient) et `marees` (courbes) : le panneau se met à jour par eux, pas par sa propre valeur.

## À faire
1. Dans la section « MARÉE » de `instructeur/environnement/panneau_environnement.gd` (et ce qui l'entoure), dans le style des réglages de vent et de courant existants (mêmes contrôles, bouton Appliquer de la même façon) :
   - **Coefficient** : 20 à 120.
   - **Port de référence** : la liste des ports de `marees`.
   - **Heure de PM** : hh:mm UTC.
   - Les champs s'initialisent sur ce qui est publié. Ils sont grisés quand la zone est à marée fixe (pas de coefficient publié).
   - Libellés en français (poste instructeur).
2. Le port de la courbe s'ouvre sur le port de référence, ou à défaut sur le premier port publié qui n'est pas une station de la Seine. Commence par trouver la cause : l'agent du serveur regarde aussi l'ordre des ports publiés. Dis ce que tu as trouvé.
3. Le panneau défile quand il est plus haut que la fenêtre, et la courbe n'est plus coupée.
4. `reseau/protocole.gd` : lecture et écriture du champ si le poste valide ses messages sortants. Change au plus juste.

## Contrôles
- Le poste s'importe et se lance sans erreur (`godot --headless --path <copie> --import`, puis un lancement court).
- Le message produit passe `lire_message` de Pytheas (`pytheas/commun/protocole.py` de `D:\CLAUDE_CODE\_SIMU\chantiers\maree_reglage`, une fois le champ écrit par l'autre agent ; sinon, vérifie la forme à la main et dis-le).
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\maree_reglage\`, au même montage que les captures précédentes (serveur de `D:\CLAUDE_CODE\_SIMU\chantiers\maree_reglage` s'il accepte déjà le champ, sinon celui de `main`, en lecture seule) :
  - le panneau avec ses réglages ;
  - le panneau en entier, défilé ;
  - si le serveur accepte, la courbe avant et après un changement de coefficient pendant l'exercice.

## Monde pour les essais
`main` n'a pas encore `monde\manche\` : le monde `manche` est dans `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide\monde\manche` (lecture seule, `maree\` et `plans_eau.json` compris). Copie-le si besoin dans `monde\manche\` de ta copie, sans le commiter ni l'ajouter à git, ou prends le montage des captures précédentes (`essais_maree\` de `chantiers\maree_monde`). Dis lequel.

## Limites
- Fichiers accordés : `instructeur/environnement/`, `instructeur/instructeur.gd` et `reseau/protocole.gd`, au plus juste. Pour tout autre fichier, dis-le au lieu de le changer.
- Ni `docs/`, ni Pytheas, ni cabine. Sessions journalisées hors de `Pytheas\enregistrements`. N'arrête que tes propres processus.
- **Ne commite pas** : l'orchestrateur relit, puis commite.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_maree_reglage.md`, 15 lignes au plus, avec la liste des captures, terminé par les références. Réponse finale : trois lignes.
