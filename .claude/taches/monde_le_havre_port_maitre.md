Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; consigne : `docs/30_monde.md`, § 7.4.1, § 7.6, § 7.8.1 étape 7, § 7.9.2). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` ; rien n'y est commité depuis le gel 3 : ne remets rien à l'état du dépôt). Aucun commit, aucun push. Cette tâche suit `monde_le_havre_bati_maitre` et ses compléments.

## But
Dernier morceau de l'étape 7 avant le gel 4 : **le port au maître**. Les grues, les passerelles des postes de ferry et les ponts qui touchent l'eau du patch entrent au maître à leur place, avec leur classe S-57. Leurs modèles 3D viendront après le gel (étape 8, banque) : ici, seulement la carte.

## Ce que l'agent principal a repéré (à vérifier, pas à croire)
- OSM : une grue dans le patch, `node/7816091786` (603 494 / 472 208, port de plaisance) ; une autre à 1 km du contour (hors sujet).
- Postes de ferry du maître : `LHV-BERTHS-0004` Terminal de Grande-Bretagne (604 790 / 471 513) et `LHV-BERTHS-0005` Terminal d'Irlande (604 495 / 471 476). La BD TOPO dessine en bâtiment un portique de passerelle sur l'eau en 604 876 / 471 556 (512 m², exclu du bâti par la fiche). OSM : `amenity=ferry_terminal` « Terminal de Grande-Bretagne » (`node/848497788`) et « Terminal de la Citadelle » (`way/69879687`).
- OSM : deux ponts au ras du contour, `way/1300045594` (97 m, vers 604 947 / 471 636, à 9 m) et `way/1300045597` (100 m, vers 604 730 / 471 717, à 5 m) ; deux portes d'écluse à 12 et 42 m du contour (`way/1341503805`, `way/1341503806`).

## À faire
1. **Grue** du port de plaisance : dis ce que c'est (BD ORTHO à 20 cm, LiDAR HD) ; si c'est bien une grue en place, objet `CRANES` (catégorie d'après la source ou ce que montre l'image, hauteur mesurée au MNS LiDAR HD comme pour un amer), table à ajouter au gabarit si elle manque.
2. **Passerelles des postes de ferry** : pour chaque poste, ce qu'il y a sur l'eau entre le quai et le navire (rampe fixe, passerelle mobile, ponton, portique), d'après le plan du SHOM déjà relevé au maître (tables `carte_*`), le SHOM vectoriel, la BD ORTHO, la BD TOPO et OSM. Entre chaque ouvrage dans la classe S-57 que le catalogue et l'usage (UOC) lui donnent, cités ; emprise d'après la source la plus fine, sous l'eau et sur l'estran la carte du SHOM primant (décision d'ETDEL du 11/11/2026). Rien n'est reconstitué de mémoire : ce que les sources ne montrent pas n'entre pas, et tu le dis.
3. **Ponts et portes** au bord du patch : dis ce qu'ils franchissent et s'ils touchent l'eau du patch. Un pont sur l'eau navigable du patch entre (`BRIDGE`, catégorie, mobile ou non, hauteur libre si une source la donne), admis hors du contour par la fiche comme les amers ; les autres sont listés avec leur motif.
4. Chaîne rejouée (`navigation --ecraser` seulement si nécessaire, `terre le_havre --ecraser`, `terre le_havre`, export, aperçu de la cellule). **Contrôles**, sortie réelle : chaque objet à sa source (écart en mètres) ; rien d'autre ne change au maître, table par table ; aucun écart au gel 3 hors ceux déjà admis ; MNT maître inchangé (md5 `a4d1be09d74702ec9a1a00047b895e0a`) ; cellule, objets et classes avant et après.
5. Une vue sur la BD ORTHO par objet entré (`build/apercus/le_havre/`), regardée, décrite.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8`. Tu ne touches qu'à `outils/monde_s57/`, à la fiche (hors `[vues_3d]`) et au maître ; ni `outils/monde_3d/`, ni `banque/`, ni `docs/`. Aucun téléchargement ; aucune fenêtre sur l'écran ; ne consulte pas le service de cartes du SHOM (seul l'agent principal le fait, par le navigateur) : sers-toi de ce qui est déjà au maître et dans `sources/`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible.

## Compte rendu, 25 lignes au plus
Ce qui est entré (objet, classe, attributs, source, écart) ; ce qui n'entre pas et pourquoi ; la sortie réelle des contrôles ; ce que tu vois sur les vues ; ce qui est douteux ou non vérifié ; ce que la 3D devra savoir ; ce qui doit entrer dans `docs/30_monde.md`. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_port_maitre.md`, terminé par ses références (documents utilisés, puis documents utiles).
