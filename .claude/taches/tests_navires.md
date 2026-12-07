Tâche : écrire les tests de la bibliothèque de navires de Pytheas. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_tests.md` (principe, où, comment, ce que tu rends).

Ton dossier : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\navires\`. Consigne de référence : `docs/40_navires.md` (§ 8 en entier).

À couvrir, une exigence par test :
- § 8.1 : les 18 fiches de `navires/` se chargent comme au serveur, sans erreur ni avertissement ; chaque navire joué a les sections exigées ; les deux maquettes de bassin (kvlcc2_l7, ferry_hiroshima_maquette) ne sont pas des navires joués.
- § 8.3 : le tableau des navires du document correspond aux fiches (dimensions, propulsion, propulseurs), navire par navire, lu dans le document lui-même.
- § 8 : tout navire simulable peut être cabine ou trafic ; aucune fiche réservée au trafic.
- § 8.2 : `estimer_navire` régénère à l'identique les fiches estimées (en mémoire ou dans `tmp_path`, jamais dans `navires/`) et garde les sections qu'il ne calcule pas, `[fiche]` et les commentaires d'en-tête compris (un autre agent corrige ce point en ce moment : s'il échoue encore à la fin, laisse le test et rapporte-le).
- § 8.5 : chaque `[modele_3d] source` a son dossier `modeles_tiers/navires_recus/<source>/` avec un `source.toml` complet (titre, auteur, lien, licence) ; `modele_importe.glb` et `manifeste.json` présents et cohérents avec la fiche (dimensions, format).
- § 8.7 et annexe I du RIPAM : positions des feux des manifestes. Les écarts connus (feu de mouillage avant à moins de 6 m au-dessus de la coque sur 8 navires de 50 m et plus ; feu « ponts » du Côte d'Opale dans la coque) sont des xfail stricts, un par navire, avec la hauteur mesurée : l'outil d'import est corrigé, le réimport des modèles validés attend le jalon 0.26.0.
- § 8.4 : la fiche PDF d'un navire se produit à la demande (`@pytest.mark.lent`, dans `tmp_path`).
- Règle 9 de `CLAUDE.md` sur kvlcc2 et ferry_eflexer : toute valeur numérique de la fiche a une source en commentaire ou la marque `# ESTIME` (contrôle par lecture du texte de la fiche).

N'écris jamais dans `navires/` ni dans `modeles_tiers/`. Un autre agent modifie en ce moment `pytheas/outils/estimer_navire.py`, `importer_modele.py` et les commentaires des fiches : un échec peut venir d'un fichier à moitié modifié ; relance une fois à la fin.
