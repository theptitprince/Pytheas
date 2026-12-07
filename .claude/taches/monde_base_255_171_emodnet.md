Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` de la **voie de la côte anglaise est** (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris), puis `monde_base_255_171.md` et son journal `journal\monde_base_255_171.md` : tu en reprends la suite. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est_255`, branche `chantier/manche_angl_est_255`, à 08e6f22 (l'orchestrateur y a fusionné 0998469 : seuil EMODnet à la maille 24ca61f, question 59, derives réunis). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scratchpad : sous-dossier `angl_est\255\`.

**Préparation seulement : aucune chaîne du monde** (`grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve` interdits), ni `derives` ni export : ils se feront dans la copie principale avec la chaîne. Tout en avant-plan. N'arrête que tes propres processus.

## 1. Extrait EMODnet commun (téléchargement autorisé, sans compte)
- Jeu `emodnet_bathymetrie_angleterre` : EMODnet DTM `emodnet__mean`, WCS 2.0.1 GeoTIFF, Long(−2.13, 1.52), Lat(50.18, 51.22), CC-BY 4.0. Une demande ; si le service répond en erreur (502, 504…), une seule nouvelle demande, puis arrête-toi sur ce point et dis-le.
- Rangé comme les autres extraits EMODnet : `Monde\sources\telechargements\emodnet_bathymetrie_angleterre\`, `source.toml`, ligne en fin de `TABLE` de `outils/monde_socle/telecharger.py`, ligne en fin de `sources/registre.csv` (licence, date). Taille au-delà de 30 Mo : arrête-toi et dis-le.
- Preuve au bit : sur leur recouvrement, les pixels de l'extrait égaux à ceux de `emodnet_bathymetrie_angleterre_est`, `emodnet_wight`, `emodnet_poole` et `emodnet_beachy` (noms exacts des dossiers sur disque) ; donne SHA-256, emprise, dimensions, nombre de pixels comparés et différents par extrait.

## 2. base_brighton sur l'extrait commun
- Fiche `config/zones/base_brighton.toml` : l'extrait commun remplace l'extrait EMODnet actuel, pour la fenêtre et sa marge ; `[mentions]` à jour.
- MNT refait, deux passes aux mêmes octets, empreinte reportée ; les 154 mailles comblées de la marge Ouest : combien restent sans source.
- Mesure sur les MNT (comme le journal) : mer de Brighton face à `base_hastings` (Peacehaven : les 53 mailles, dont 4 à 100 m du bord, doivent disparaître avec le seuil à la maille ; sinon chiffre-les), face à `base_large_sussex` (égale au bit) et face à `base_wight` (copie `chantiers\manche_angl_ouest`, lecture seule). Marche à terre au bord Est, classe dite.
- `python -m outils.monde_s57.base_balisage --zone base_brighton --compter` s'il existe dans la copie ; s'il trouve des objets, ajoute "shom_balisage" et "osm_overpass_manche" à `[mentions].registre`.

Outils communs : aucun changement ; si l'un est nécessaire, arrête-toi et dis-le. N'écris que dans ta copie, ton scratchpad, le dossier du téléchargement, `telecharger.py`, `registre.csv`. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`, ni à `chantiers\manche_angl_est`, ni à `outils/monde_socle/maree_*.py`.

**Commit** sur `chantier/manche_angl_est_255` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — tuile 9/255/171 (préparation, avant la chaîne) : … » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; ni MNT ni donnée tierce ; en-tête ETDEL sur tout fichier neuf.

## Compte rendu
Ajoute en fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_171.md` une section « Extrait commun (27/11/2026) », 12 lignes au plus : téléchargement et preuve au bit ; fiche, MNT, mailles comblées ; coutures mesurées ; balisage ; commit ; ce qui n'a pas été fait ou vérifié. Mets à jour les références. Réponse finale : cinq lignes, dont les lignes de `TABLE` et de `registre.csv` et le SHA-256 de l'extrait (pour la voie ouest).
