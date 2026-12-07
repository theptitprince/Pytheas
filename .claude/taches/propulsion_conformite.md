Tâche : conformer la propulsion de Pytheas au § 5.4 et au § 5.6, d'après les écarts établis par les tests de `Pytheas/tests/propulsion/` (échecs attendus stricts). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_corrections.md` (décisions d'ETDEL : `docs/` est la référence et le code s'y conforme ; règles de travail). Consigne : `docs/10_physique.md` § 5.4, § 5.6 et leurs « À faire ».

Écarts :
1. § 5.6 : les propulseurs latéraux sont alimentés dès qu'une ligne est en mode manœuvre ; le code exige toutes les lignes (2 tests).
2. § 5.4 : levier à 100 % = environ 65 % de P_D_max ; le code donne 100 %.
3. § 5.4 : Y* et N* des « autres navires » : les 9 navires estimés à une ligne (porte-conteneurs, pétroliers, transporteur de voitures, chalutiers) portent −0,032 et +0,019 (valeurs du KVLCC2) au lieu de −0,048 et +0,0166. La correction est dans `pytheas/outils/estimer_navire.py`, puis régénération des fiches estimées.
4. § 5.4 : marge du limiteur de couple sous 1,1 pour `conteneurs_cma_cgm_marco_polo` (1,03) et `conteneurs_elance` (0,99) : trouve d'où vient la marge (estimation ou machine) et conforme.
5. § 5.4 : 12 lancements alternés sans recharge : compresseurs arrêtés, le 12e est refusé à 9,9 bar (fiche du KVLCC2 : 12). Trouve si c'est la consommation par lancement, le seuil ou la capacité, d'après leurs sources, et conforme sans retoucher une valeur publiée.

Règle 1 de `CLAUDE.md` : ne retouche jamais un coefficient publié pour faire passer un essai ; une valeur ESTIME se change seulement si sa méthode le justifie, et tu l'écris en commentaire.

Périmètre : `pytheas/serveur/physique/` (machine, hélices, propulseurs latéraux), `pytheas/serveur/commandes.py` si l'alimentation des propulseurs y vit, `pytheas/outils/estimer_navire.py`, `navires/*/navire.toml` (régénération par l'outil seulement), `tests/propulsion/` (retire seulement les marques d'échec attendu que ta correction fait passer).

Vérification : `.venv/Scripts/python.exe -m pytest tests/propulsion tests/navires tests/noyau -q` ; banc complet de l'E-Flexer, du KVLCC2 et des deux porte-conteneurs (`.venv/Scripts/python.exe -m pytheas.banc_essais --complet --rapport --navire <nom> --sortie <dossier temporaire>`, en parallèle) : synthèse avant (rapports dans `C:\Users\Etienne\AppData\Local\Temp\revue_banc\<navire>\`) et après ; aucun navire ne sort d'un critère OMI sans que tu le rapportes.

À la fin, écris ton rapport (fichiers modifiés, chiffres avant et après, ce qui reste) dans `.claude/taches/journal/propulsion_conformite.md`, et rends-le aussi en réponse.
