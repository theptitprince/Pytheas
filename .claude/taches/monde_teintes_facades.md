Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règles 9 et 10). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`, lis `monde_passe_google_earth_sainte_adresse.md` (point « Causes »), `monde_bati_niveaux.md` et `monde_toits_pointes.md` (section « Reprise ») : les changements de `bati.py` et `bati_enrichi.py` (pente bornée) sont dans l'arbre, non commités ; garde-les. Regarde aussi les panoramas `D:\CLAUDE_CODE\_SIMU\captures\monde_urbanisme_panoramas\00_planche.png`.

## Constat
62 % du bâti vu de l'eau sort en brique rouge, au Havre comme à Sainte-Adresse. Le style des murs vient du matériau des fichiers fonciers, c'est-à-dire de la structure du mur et non de son parement. Or la plupart des façades sont enduites claires, avec des toits d'ardoise. L'immeuble blanc à gradins LHV-BUISGL-8454 sort en brique, et quatre bâtiments blancs (15438, 1469, 1454, 8436) en brique ou en bac gris.

## But
1. Trouve où le style des murs est choisi (`bati.py`, `banque_bati.py`, l'attribut du maître), et mesure la répartition des styles du bâti vu de l'eau, par commune et par époque si la source la donne.
2. Corrige la règle à la cause, d'après une source ouverte et citée, et pas au jugé. Pistes :
   - la teinte des toits et des murs mesurée sur la BD ORTHO, comme pour les toits aujourd'hui ;
   - la BD TOPO (`MATERIAUX_DES_MURS`, `USAGE`) ;
   - l'époque de construction, pour la reconstruction Perret.

   La brique ne reste que là où une source la dit visible : façade mesurée rouge, bâtiment de brique connu. Toute valeur faute de source est marquée `# ESTIME`, avec sa méthode. Ne change pas les couleurs des styles déjà mesurées sur les modèles Perret et la résidence de France d'ETDEL.
3. **Contrôles** : `monde --tuile` sur 15/16393/11185, 15/16397/11187 et 13/4097/2795, plus une tuile de Sainte-Adresse ; sortie dans ton scratchpad, deux passes aux mêmes octets. Donne la répartition des styles avant et après. Fais une planche avant et après, vue de l'eau, dans `D:\CLAUDE_CODE\_SIMU\captures\monde_teintes_facades\`.

**Fichiers** : `outils/monde_3d/bati.py`, `bati_enrichi.py` et `banque_bati.py` seulement. Un agent `monde_s57` modifie en même temps `outils/monde_s57/` et les maîtres : n'y touche pas. Si la bonne correction passe par le maître, dis-le et décris-la, sans l'écrire. Ne lance pas la production complète. Aucun commit, aucun téléchargement de plus de 50 Mo sans le dire. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_teintes_facades.md`, 12 lignes au plus, avec ses références. Réponse finale : quatre lignes au plus.
