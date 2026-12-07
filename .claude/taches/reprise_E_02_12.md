<!-- ETDEL © 2026 — reprise de la chaîne E, le 02/12/2026 (orchestrateur du monde) -->
# Reprise de la chaîne E, le 02/12/2026

## État au 01/12, 22 h 10
- `chantiers\fusion_seine`, tête 0edd5bd, tout est commité.
- Monde E construit dans `build\monde` : version **94c3be8c5719**. Pyramide, grilles, monde, données moteur et paquet ont passé leurs contrôles, `monde` compris (deux passes, mêmes SHA).
- Relevé des octets de E : `<scratchpad>\octets_E.sha`. Le monde distribué de la chaîne D (f31e776bc272) est intact dans `fusion_seine\monde_D`.
- Recette lancée par erreur à 22 h 02, après la demande de la reporter. Son script parent est arrêté, mais ses processus python (9716 et 12168) n'ont pas pu être tués. Elle ne fait que lire le monde et écrire `build\recette` ; si l'arrêt du PC la coupe, rien n'est perdu. **Elle est à refaire en entier demain**, même si elle a fini.
- Journal de la chaîne : `<scratchpad>\chaine_E.log`. Scratchpad : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad`.

## Ordre de demain matin
1. Tâche `morfac_controle.md` : la règle des MORFAC par CATMOR et l'essai du rayon. Ce contrôle est dans `monde --controle` : si le code de `controler_ouvrages` change, rejouer le contrôle sur `build\monde` sans reconstruire, si possible. Sinon, refaire l'étape monde (77 min), puis les données moteur et le paquet.
2. **maree_cours_eau** : regarder si les fonds de 25 m des tuiles de niveau 9 ont changé dans le couloir de la Seine, à Tancarville. Si oui, le relancer, puis refaire les données moteur et le paquet.
3. `recette --monde` (environ 55 min).
4. `preuve --monde` (environ 1 h 40), puis `paquet --monde --controle`.
5. Table des octets face à D : faire le relevé de `monde_D`, ou employer `--build-avant`. Les fiches d'avant sont au commit a20a518, avec `--regle-sol`.
6. Copier le monde conforme (`build\monde` vers `monde_E`) avant tout autre calcul.
7. Rapport à l'orchestrateur général :
   - les 11 cellules à l'édition +1 (BRIGH, DOVER, SOLNT, WIGHT, BEACH, HASTI, BESIN, HAGUE, XX5ANTIF, XX4ANAPP, XX3SEINE) ;
   - le compte des MORFAC par CATMOR ;
   - les verdicts à rendre au balisage : 4 fenêtres et Calshot Spit.
