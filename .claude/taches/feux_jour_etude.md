<!-- ETDEL © 2026 — tâche : feux éteints le jour, étude avant de coder (aucune modification) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. **Étude seule : tu ne modifies aucun fichier, hors ton compte rendu.** N'ouvre aucune fenêtre.

Lis `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/50_postes.md` le § 9.3, le § 11.2, le § 11.9 « Feux », l'« À faire » 0.32.0 « Feux éteints le jour » et la question ouverte 5 ; dans `docs/30_monde.md`, ce qui touche aux feux du balisage et aux feux à terre (§ 7.8 ; cherche « feu »).

## Besoin (ETDEL, 17/11/2026)
Les feux de navigation et les feux des marques, sur le décor, le paysage et le trafic, sont éteints en journée et allumés seulement du crépuscule nautique à l'aube nautique.

## À rendre
1. **Inventaire** de tout ce qui allume un feu aujourd'hui, fichier:ligne, avec la condition d'allumage : serveur Pytheas (`D:\CLAUDE_CODE\_SIMU\Pytheas` : `feux_navire.feux_pnj`, trafic, soleil publié, visibilité), Phileas (`D:\CLAUDE_CODE\_SIMU\Phileas` : `socle/feux.gd`, balisage et feux à terre dans `poste/vue3d/`, feux des navires dans `navires3d/`, carte et ECDIS s'ils dessinent un feu allumé), contrat du monde (`balisage.json`, phases des feux), et la copie `chantiers\pyramide_phileas` si la vue 3D des tuiles y change la donne (lecture seule). Dis aussi quelles lumières ne sont **pas** des feux de navigation (éclairage des ponts, villes, fenêtres) et ce qui les allume.
2. **Qui décide** : règle 2 (« Python calcule, Godot affiche ») : la hauteur du soleil est-elle déjà publiée aux postes, sous quel champ ; le poste a-t-il de quoi décider sans calculer ; faut-il un champ de plus au protocole (si oui lequel, compatible, version inchangée).
3. **Le réel** : à quelle hauteur du soleil s'allument les feux du balisage (cellule crépusculaire des bouées et des phares : cherche les valeurs publiées, AISM/IALA, Phares et Balises) et ce que dit le RIPAM pour les navires (r. 20 : du coucher au lever du soleil, et par visibilité réduite). Dis clairement où la demande d'ETDEL (crépuscule nautique) s'écarte de ces textes ; sa décision prime, on la lui montre seulement. Sources citées, rien de mémoire.
4. **Solution la plus simple** : le plus petit changement qui tient tout (un seul seuil, à un seul endroit si possible), fichiers touchés par dépôt et par agent (`scenarios`, `rendu3d`, `interface`, Monde), ce qui relève de l'orchestrateur du monde (`Phileas/poste/vue3d/`, décor de Monde), essais à prévoir.
5. **Choix à poser à ETDEL**, questions fermées avec leur défaut : seuil (défaut de la consigne : soleil sous −6° ; relève que le crépuscule nautique va de −6° à −12° et dis ce que chaque lecture change en minutes au Havre) ; allumage par visibilité réduite (défaut : gardé) ; feux du navire joué réglés à la main (défaut : non concernés) ; feux à secteurs et phares (mêmes règles ?) ; tout autre point trouvé en chemin.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\feux_jour_etude.md`, court (deux pages au plus), terminé par une liste de références (documents utilisés, puis utiles).
