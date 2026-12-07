Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.6.2, § 7.6.4, § 7.11.4 et la question ouverte 11). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/` (les seuls champs dits ci-dessous), `config/zones/le_havre.toml` (table `[terre_pleins]` et commentaires), `outils/monde_s57/fonds.py`, `outils/monde_s57/squelette.py` et `build/apercus/le_havre/`. Aucune autre tâche ne tourne : tu es seul sur le maître.

## But
ETDEL rouvre le squelette gelé du Havre pour **corriger des cotes d'ouvrages** trop basses face à la marée. L'audit (`build/rapports/le_havre_cotes.md`, outil `outils/monde_s57/audit_cotes.py`, commit `9b65720`) a montré que le zéro du LiDAR est bon et que la médiane sur l'emprise sous-cote les ouvrages étroits. Rien d'autre ne change au squelette : ni géométrie, ni identifiant, ni autre attribut.

## Cotes à écrire (`x3d_hauteur`, mètres au-dessus du niveau moyen), validées par ETDEL
| Objet | Avant | Après | Règle |
| --- | --- | --- | --- |
| `LHV-SLCONS-0030` digue Augustin-Normand et sa terre de même emprise | +4,00 | +4,55 | sommet des bordures du couronnement : quantile 90 % du LiDAR sol sur l'emprise (4,54), et non le tablier (+4,0) |
| `LHV-SLCONS-0034` digue Charles Olsen et `LHV-LNDARE-0034` | +3,00 | +4,10 | audit : paliers du LiDAR à la racine, couronnement continu sur l'orthophoto |
| `LHV-SLCONS-0021` (talus) et la terre qu'il borde si elle porte sa cote | +3,10 | +4,15 | audit |
| `LHV-SLCONS-0032` digue Sud et `LHV-LNDARE-0032` | +4,80 | +5,15 | audit |
| `LHV-SLCONS-0019` et sa bande `LHV-LNDARE-0021` | +4,60 | +5,00 | audit |
| `LHV-SLCONS-0035` épi (sans cote) | — | +5,05 | audit, `# ESTIME` : estacade sur pieux vue par le LiDAR surface sur la moitié de sa longueur |

La jetée CIM (`LHV-SLCONS-0018`, `LHV-LNDARE-0020`) garde +4,30 : c'est la cote relue par ETDEL. Vérifie les identifiants et les paires SLCONS / LNDARE dans le rapport d'audit et dans le maître avant d'écrire ; s'ils ne concordent pas avec ce tableau, suis le maître et dis-le.

## À faire
1. Écris ces cotes au maître, chaque objet touché portant `ecart` et `ecart_motif` (cote relue par profils en travers, audit du 11/11/2026 ; pour la digue Augustin-Normand : sommet des bordures), et reporte-les dans `[terre_pleins]` de la fiche pour que `squelette le_havre` passe.
2. `outils/monde_s57/fonds.py` : son contrôle « squelette inchangé depuis `le_havre-gel-1` » compare toutes les couches hors `DRGARE_A` ; depuis l'étape 6 (navigation) il échoue. Il ne doit porter que sur les couches du squelette (`SLCONS_L`, `SLCONS_A`, `LNDARE_A`, `COALNE_L` et la table des plans d'eau si elle existe). Après ta correction il doit ne signaler **que** les cotes du tableau ci-dessus : fais-lui lister les écarts au repère du gel (objet, champ, avant, après) au lieu de s'arrêter au premier, et vérifie que la liste est exactement celle attendue. L'agent principal reposera les repères après la validation d'ETDEL.
3. Régénère le MNT maître (`python -m outils.monde_s57.fonds le_havre`, sans `--ecraser`) : digues et terre-pleins à leur nouvelle cote, fonds dragués et le reste identiques maille pour maille (dis combien de mailles changent et où). Relance `squelette le_havre` et `navigation le_havre` : tout passe, hors le contrôle du gel qui liste les cotes changées.
4. `outils/monde_s57/squelette.py` : pour les zones suivantes, sans rien recalculer au Havre, la cote d'une digue est le quantile 90 % du relief sur son emprise et non la médiane ; dis ce que cela donnerait pour chaque digue du Havre, à côté des cotes retenues.
5. Refais le tableau des revanches de tous les quais, digues et terre-pleins : pleine mer du coefficient 95 (+3,15 m) et du coefficient 120 (+3,84 m) du simulateur, plus haute mer astronomique réelle (+3,60 m). Liste ce qui reste à moins de 0,5 m au coefficient 120.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. Identifiants `id_monde` jamais réattribués. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. Aucun téléchargement. N'ouvre aucune fenêtre ; pour écrire dans le GeoPackage sans casser son index spatial, `pyogrio` (réécriture d'une couche).

## Compte rendu, 30 lignes au plus
Les cotes écrites (objet, avant, après) et tout écart au tableau ; la liste que rend le contrôle du gel ; les mailles du MNT changées ; la sortie réelle des contrôles ; le tableau des revanches ; ce qui est douteux ou non vérifié.
