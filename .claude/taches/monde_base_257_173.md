Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (une règle neuve sur la palette du sol et le contrôle final du paquet). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (c061611 = `chantier/3D` : les deux voies et la marée de la Seine y sont fusionnées ; monde fae84748b4c2). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

**Ordre changé par l'orchestrateur** : tu fais 9/257/173 (Dieppe) avant 9/257/174, qui porte la Seine jusqu'à Rouen et attend que la marée du fleuve soit prolongée (outils de marée, hors des voies).

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_256_173.md`, `monde_raccord_256_173.md`, `monde_cours_eau_classement.md`, `monde_base_extension_preparation.md` (pavage des fenêtres D2…), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
Ta copie n'a pas de monde construit à c061611 : copie `build/monde` depuis `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\monde` (robocopy ; le code 1 veut dire « copié ») avant que l'agent de la palette ne le refasse, et vérifie qu'il est à fae84748b4c2 ; s'il ne l'est plus, prends-le tel quel et dis la version. Rejoue `recette --monde` et la preuve ; ne rejoue pas `monde --controle` ici.

## 1. Tuile 9/257/173, en base seule
Côte de Saint-Valery-en-Caux à Dieppe et au Tréport, et le large.
- **Fenêtres** : `base_dieppe` (0°30' à 1°24' E, 49°45' à 50°15' N) couvre presque toute la tuile (0,703125° à 1,40625° E). Dis ce qui manque (bande à l'est de 1°24' E, nord de 50°15' N) et d'où cela viendra : fenêtre voisine du pavage (`base_somme`, `base_large_somme` : fiches pilotes) entrée au prochain rang de ta voie (21), ou fenêtre bornée sur la tuile comme `base_large_caux` si la carte d'une fiche pilote dépasse les tuiles du monde (le défaut de lecture de la recette au bord n'est pas encore corrigé).
- **Ports et cours d'eau** (§ 7.5.2) : Saint-Valery-en-Caux, Dieppe (ferries et commerce), Le Tréport (commerce), l'Arques, la Béthune, l'Eaulne, la Bresle, la Saâne, le Dun. Dans la base, pas de port au détail (§ 7.5.1 : la base ignore les ports) : classe seulement l'eau. Simulé ce que les navires de commerce de 50 m naviguent (source citée : carte, instructions nautiques, Pub 191, site du port), le reste en décor derrière une barrière invisible écrite en WGS84 dans la fiche. Un bassin simulé tenu par une écluse ou des portes : note-le pour un `[[plans_eau]]` (ne touche pas aux outils de marée).
- **Tuiles de 11** : les tuiles de 11 côtières de 257/173 entrent dans `config/monde.toml` ; dis lesquelles et pourquoi.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : la cellule de `base_dieppe` entre au monde si elle n'y est pas (dis son édition) ; les autres cellules ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml`. La tuile agrandit l'emprise du monde : **`monde` complet**, pas `--tuile` (règle des voies), sauf si l'agent de la palette a corrigé `monde.py` dans `chantier/3D` et que l'orchestrateur te l'a fait fusionner. Puis `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle`, et `paquet --monde --controle` de nouveau, à la même version.
- **Si la recette échoue seulement par le défaut de lecture au bord du monde** : ne touche pas à `recette.py` ; arrête-toi avant le commit de la tuile et dis-le.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_257_173\` : la tuile vue de haut, la cellule relue, la jointure des cellules. Trois vues au plus.

N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (l'autre voie travaille dans `chantiers\manche_sud`, l'agent de la palette dans `chantiers\3D`).

**Commit** sur `chantier/manche_nord` (règles des voies) : message commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/257/173 » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_257_173.md`, 20 lignes au plus : point de départ ; fenêtres et cellules ; ports et cours d'eau ; tuiles de 11 ; mailles sans source ; outils communs ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; le commit. Termine par les références. Réponse finale : cinq lignes.
