Tâche : écrire les tests du trafic et des scénarios de Pytheas. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_tests.md` (principe, où, comment, ce que tu rends).

Ton dossier : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\scenarios\`. Ton périmètre de lecture : `pytheas/serveur/trafic/` et `pytheas/serveur/scenario/`. Consigne de référence : `docs/50_postes.md` § 9 (trafic) et § 10.1 (scénario), `docs/00_cadre.md` § 2 (pas de missions) et § 4.8.

À couvrir, une exigence par test :
- § 9.1 : modèle cinématique du trafic (cap, vitesse, accélérations et taux de giration bornés tels que le § les donne), déterministe.
- § 9.2 : routes (points WGS84, arcs, vitesses par segment), fin de route selon ce que dit le § ; modification d'une route en cours.
- § 9.3 : statut, feux et marques du trafic selon son statut et l'heure d'éclairage.
- « Le trafic est uniquement simulé » : aucun chemin d'entrée d'un flux AIS réel.
- § 10.1 : un scénario n'est qu'une situation de départ : format lu, erreurs claires sur une fiche fausse (zone inconnue, navire inconnu, position hors zone), aucun champ de mission, d'objectif ni de déclencheur accepté ; le scénario d'essai `pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml` se charge.
- Trafic en direct sur un monde en mémoire (`charger_exercice(...).monde`) : ajouter, déplacer, retirer un navire de trafic ; le cas « déplacé puis retiré avant le pas suivant » ne doit pas arrêter le monde (un autre agent corrige ce plantage en ce moment dans `monde.py` : s'il échoue encore à la fin, laisse le test et rapporte-le).
- Tout navire de la bibliothèque (`navires/`) peut être navire de trafic (§ 8, § 9).

Ne teste pas ce que les « À faire » rangent plus tard (comportements RIPAM, dérive du trafic sous le courant, dispositif de séparation). Hors de ta tâche : `pytheas/commun/geo.py`.
