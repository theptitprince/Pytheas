Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de la côte anglaise est** (tuiles 9/256/171, 9/257/171, 9/255/171 ; rangs 90 à 99). Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris) : elles s'appliquent telles quelles. Copie, branche et commit de départ : donnés dans le message de lancement (coupée de `chantier/3D` après la fusion de 9/256/171). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_est\257\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_base_256_171.md` et les journaux `journal\monde_base_256_171.md` et `journal\monde_raccord_256_171.md` (Hastings, ton modèle direct : même méthode, mêmes clés de fiche) ; `journal\monde_base_256_172.md`, `journal\monde_raccord_256_172.md` (Beachy Head) ; les journaux de `base_opale` (9/258/171) et de `base_large_berck` (9/257/172) ; `journal\monde_cours_eau_classement.md` ; `journal\monde_base_257_173.md` (ports simulés en base). Puis `docs/30_monde.md` § 7.3.4, 7.4.1, 7.4.2, 7.5.2, 7.6.4, 7.12, et les questions 45, 56, 59, 60 et 62.

## Règles d'ETDEL
- 21/11/2026 : la côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 24/11/2026 : règles et décisions à la lettre, sans cas particulier ; un écart à la réalité se note, il ne se corrige pas par une exception.
- Terre anglaise (question 45) : OS Terrain 50 accordé pour le relief à terre ; attribution « Contains OS data © Crown copyright and database right 2026 » dans `[mentions]` ; donnée jamais versionnée.
- 25/11/2026 : tous les téléchargements sont autorisés, sans compte ni connexion, rangés : `Monde\sources\telechargements\<jeu>\` avec son `source.toml`, une ligne en fin de `TABLE` de `outils/monde_socle/telecharger.py`, une ligne en fin de `sources/registre.csv` (licence, date, empreinte), mention au `[mentions]`. Vérifie d'abord qu'un jeu n'est pas déjà sur le disque. Si un service demande un compte, arrête-toi et dis-le. Liste chaque jeu pris au compte rendu (source, URL, licence, taille, usage).

## Décisions de l'orchestrateur général du 26/11/2026 (après la préparation, commits 510c19b et 3158a49)
- **Couture, règle générale** : une couture se juge sur les fenêtres ; la marge rectangulaire d'un MNT hors de sa fenêtre ne compte pas (Kingsdown, 94 mailles hors de la fenêtre d'Opale). Si `base_couture` doit changer : plus petit changement général (masque par la fenêtre de chaque base), prouvé sur toutes les coutures déjà jugées (même verdict) ; aucune exception propre à Opale ; si un verdict existant change, arrête-toi et dis lequel. Note les 94 mailles et leur écart ; propose la phrase pour § 7.10.5.
- **Rye** : lis d'abord le site du port (sans compte) ; 50 m ou plus reçus au commerce : simulé avec son chenal, source citée ; sinon décor et chenal retiré (§ 7.5.2 à la lettre). Cite la page lue dans les deux cas.
- Douvres simulé, Folkestone en décor, Le Colbart en classe G : accordés.
- Ordre de reprise : ces deux points, puis recoupe après la fusion de la question 59 (et de Newhaven, XX3HASTI éd. 2), coutures Hastings et Berck rejouées, question 59 rechiffrée, puis la chaîne sur feu vert.

## Reprise du 27/11/2026 (décisions du général, 26/11 au soir ; état : 26a271a Newhaven 70 m, 475d164 base_couture remis, 3e446f2 fiche base_opale)
Dans cet ordre : (1) recoupe sur la question 59 dès le « monde prêt » ; (2) `base_fonds.main` : RGE ALTI sur la terre française, OS Terrain 50 seulement là où le RGE ALTI n'a pas de valeur et où la fiche le liste (§ 7.4), plus petit changement, sans option propre à Opale, toutes les fiches de base aux mêmes octets sinon arrêt, « monde » prévenu avant le commit ; (3) MNT d'Opale sans EMODnet (si la couture inchangée arrête sur l'estran de la marge : revenir avec le chiffre, rien de plus) ; fenêtre d'Opale aux mêmes octets, XX3OPALE éd. + 1 chiffrée, autres cellules aux mêmes octets ; (4) chaîne commune 257/171 + Newhaven sur feu vert.

## Sources attendues
- `emodnet_bathymetrie_angleterre_est` : déjà sur le disque, couvre la tuile jusqu'à 1,409° E ; `[sources].large_secours`, LAT ramené au NM par `maree/ZH.f32`, pixels plus hauts que la PM95 non lus.
- Trait de côte : l'extrait Overpass `sussex_kent` s'arrête à 1,10° E ; il en faut un de plus qui couvre la tuile jusqu'à 1,40625° E (Folkestone, Douvres), même requête et même forme que `sussex_kent`, à télécharger.
- Eau intérieure : l'extrait Geofabrik `kent` (`https://download.geofabrik.de/europe/united-kingdom/england/kent-latest.osm.pbf`, ODbL 1.0) en `[sources].osm_eau`, comme `base_hastings` ; `east_sussex` (déjà sur le disque) pour la Rother côté Rye s'il le faut.
- Relief : OS Terrain 50, dalles TQ et TR du paquet GB déjà sur le disque (une extraction du zip local n'est pas un téléchargement).

## 1. Tuile 9/257/171, en base seule
La tuile va de 0,703125° E à 1,40625° E et de 50,7364551° à 51,1793430° N ; son bord Nord est le bord du monde (rien au-delà). Elle porte la côte de Hastings (Est) à Douvres : Rye et la Rother, Camber, Dungeness, Romney Marsh, Hythe, Folkestone, Douvres.
- **Fenêtre** `base_douvres`, code **BDOV**, cellule **XX3DOVER**, **rang 91**, bornée sur toute la tuile :
  - côté Ouest : les sommets Est de `base_hastings`, repris tels quels ([642411.65 ; 660925.27] et [643748.25 ; 611668.46]) ; même liste `nm_odn` que `base_hastings` pour qu'il n'y ait pas de marche à terre au bord ;
  - côté Sud : les sommets Nord de `base_large_berck`, repris tels quels ;
  - côté Est : les sommets Ouest de `base_opale`, repris tels quels ;
  - bord Nord au bord de la tuile, arrondi comme `base_hastings` ;
  - mer égale au bit, côte et isobathes jointives à 0,00 m avec XX3HASTI, XX3LBERK et XX3OPALE ;
  - mêmes clés de fiche que `base_hastings`, transformateur exact, `[mentions]` complètes, cellule en édition 1.
- **Terre** : relief OS Terrain 50 ; ODN ramené au NM par la méthode de `base_hastings` (marégraphes à niveau moyen publié en ODN, interpolés, source citée, `# ESTIME`), prolongée vers l'Est par Douvres si un niveau moyen y est publié ; trait de côte à la PM95 du lieu (`maree/PM95.f32`). Dis le relief des falaises de Douvres et de Folkestone face à une source ouverte (Pub 191 ou autre).
- **Mer** : MNT de façade HOMONIM NM ; EMODnet là où il manque ; la carte du SHOM si la collection d'ETDEL la couvre au niveau 14 au moins (sinon dis-le). Aucune maille sans source. Le banc de la Varne et le Ridge (Le Colbart), s'ils sont dans la tuile : dis leur cote face à la carte.
- **Cours d'eau et ports** (§ 7.5.2, lu sur la carte, la Pub 191 ou le site du port, jamais demandé à ETDEL) : classe le port de Douvres, Folkestone, la Rother et Rye Harbour, le canal militaire de Hythe, et tout autre plan d'eau que tu trouves. Simulée : la partie naviguée en commerce par des navires de 50 m (en eau, fonds, marée) ; le reste en décor derrière une barrière invisible au maître. Un bassin tenu par une écluse : `[[plans_eau]]`, chaîne de la marée, PM − 0,50 m, s'il est simulé ; noté seulement s'il est en décor. La base ignore les ports (ni quai, ni digue : question 60). Décision d'ETDEL du 26/11/2026 (§ 7.10.5) : un port ou chenal classé simulé que le fond mesuré ferme à la BM reçoit la profondeur publiée (source citée) le long du chenal balisé jusqu'au poste, par la clé de fiche commune de `base_fonds.py` (donnée au lancement) ; tracé et largeur `# ESTIME` dits ; jamais plus profond que le publié ; ni quai ni ouvrage ; contrôle : port relié à la mer à la BM. Classe G du § 7.10.5 (ETDEL, 26/11/2026) : une base plus profonde que la carte est admise sans seuil, listée au compte rendu ; seul un port simulé fermé à la BM est arrêtant. Écris le classement dans `[eau.classement]`, une ligne par plan d'eau avec sa source.
- **ZH et PM95 du lieu** (question 59 ; ne touche pas à `monde.py`) : la session « monde » corrige `monde.py` (niveaux du lieu, seuil des polders) avant ton départ. Vérifie sur ta tuile ce qu'il donne : nœuds d'eau entre le ZH du monde (−4,79 m) et le ZH du lieu, et terres basses (Romney Marsh, Walland Marsh, la vallée de la Rother) peintes ou non en estran : surfaces, tuiles touchées. Un écart restant se dit, il ne se corrige pas dans ta voie.
- **Tuiles de 11** : celles qui portent la côte ou un estran au-dessus du ZH du lieu, mêmes critères que `base_hastings` ; dis lesquelles et pourquoi, avec la distance à la côte des autres.
- **Monde** (avant de lancer la chaîne, préviens l'orchestrateur et attends son feu vert : le PC est partagé) : lignes de ta voie seulement dans `config/monde.toml` (`[maitres]` en ordre croissant des rangs, fenêtre en fin de la liste `base`, tuiles de 11 et de 9, commentaires datés). Puis :
  1. `grilles --controle`, deux fois si la première s'arrête sur « fonds_25 change » ;
  2. `monde --tuile 9/257/171 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle` ;
  4. `paquet --monde --controle` ;
  5. `recette --monde` ;
  6. `preuve --monde` ;
  7. `monde --controle` ;
  8. `paquet --monde --controle`, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée, disque = manifeste.
- **Outils communs** : seulement si nécessaire ; toutes les autres fenêtres aux mêmes octets, prouvé sur trois au moins (dont `base_hastings` et `base_opale`), sinon arrête-toi et dis-le. Chaque changement se dit, fichier par fichier. Jamais `outils/monde_socle/maree_*.py`.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_257_171\`, trois au plus : la tuile vue de haut, Douvres (eau, classement, fonds), une jointure (avec XX3OPALE ou XX3HASTI, la plus délicate).

N'écris que dans ta copie, ton scratchpad, les sous-dossiers de tes téléchargements et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde sur la machine. Si l'orchestrateur annonce une plage de calme, suspends tes calculs. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur ta branche, contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/257/171 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; ni MNT, ni donnée OS, OSM ou EMODnet dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_257_171.md`, 20 lignes au plus, dans cet ordre : point de départ ; téléchargements ; fenêtre, sommets, cellule ; terre (relief, ODN vers NM, côte) ; mer et sources ; cours d'eau et ports, classement ; ZH et PM95 du lieu, chiffrés ; tuiles de 11 ; mailles sans source ; outils communs ; monde, recette, preuve ; ce que le raccord devra regarder ; le commit ; ce qui n'a pas été fait ou vérifié. Termine par les références (documents utilisés, puis utiles). Réponse finale : cinq lignes.
