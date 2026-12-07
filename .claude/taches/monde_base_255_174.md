Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie sud**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud`.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_manche_inventaire.md`, `monde_base_255_175.md`, `monde_raccord_255_175.md`, `monde_cours_eau_classement.md`, `monde_outils_tuile.md`, et le journal du pilote `monde_base_bessin.md` (pavage de `base_bessin` et `base_large_barfleur`, validé par ETDEL le 15/11/2026). Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## 0. Point de départ
Avant toute chose, rejoue dans ta copie `monde --controle`, `recette --monde` et la preuve, et vérifie que le monde de ta copie a le même hachage que celui de `chantiers\3D` au moment de la coupe (il t'est donné au lancement). S'il diffère, arrête-toi et dis-le.

## 1. Tuile 9/255/174, en base seule
Le large devant Le Havre et Antifer, de 0°42' O environ à 0°. Toute en mer. Au nord de 49°45' N et à l'ouest de 0°24' O, ses 299 592 mailles de 25 m n'ont pas de source : elles attendent la fenêtre `base_large_barfleur`, dont la fiche et le maître existent (pilote non validé) mais qui n'est pas au monde.

- **`base_large_barfleur`** : fais-la entrer au monde sur le modèle de `base_bessin` (entrée au rang 10) : refais-la si `base_fonds` ou la chaîne ont changé depuis le pilote, et chiffre ce qui change ; pavage C2, transformateur exact, `[mentions]`, premier rang de ta voie, cellule en édition 1. Dis si sa fenêtre déborde de la tuile et ce que cela implique pour les tuiles suivantes de ta voie.
- **Autres mailles sans source** de la tuile : liste-les et dis d'où elles viendront.
- **Cellules** : `base` (XX3SEINE) et `base_bessin` (XX3BESIN) bordent la tuile ; leurs octets ne changent que pour une raison dite.
- **Monde** : la fenêtre dans `config/monde.toml` (lignes de ta voie seulement) ; une tuile toute en mer n'a pas de tuile de 11 (dis-le si tu en trouves une côtière). Puis `grilles`, `monde --tuile 9/255/174 --controle`, `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve. Deux passes aux mêmes octets, recette CONFORME, preuve passée, `monde --controle` au bout.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_174\` : la tuile vue de haut, la cellule neuve relue, la jointure avec XX3SEINE et XX3BESIN. Trois vues au plus.

N'écris que dans ta copie, le scratchpad, `Monde\sources\telechargements\` et le dossier des vues.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_174.md`, 20 lignes au plus : point de départ ; `base_large_barfleur` (ce qui a changé depuis le pilote, rang, cellule) ; mailles sans source ; changements d'outils communs ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; les commits. Termine par les références. Réponse finale : cinq lignes.
