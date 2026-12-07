<!-- ETDEL © 2026 — tâche : Phileas ECDIS, passe de style (inspiré du VisionMaster FT, plus fini) -->
Tâche (agent interface), après l'étape 5 (`phileas_ecdis_capteurs.md`) : même chantier Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas` (branche `chantier/ecdis`), même périmètre, mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Demande d'ETDEL (15/11/2026)** : « On peut coller au style [Sperry], ou du moins s'en inspirer fortement, mais faire un plus joli, moins carré. » Aujourd'hui : cases rectangulaires à bords durs, tailles de texte et marges inégales, vides dans le CID (`captures/ecdis/main_menu_routes.png`, `vue_ensemble_day_bright.png`).

## Ce qui est voulu
1. **Un seul thème pour tout l'écran ECDIS** (`poste/ecdis/theme_ecdis.gd` ou équivalent) : boîtes, boutons, onglets, champs, fenêtres, menus, construits une fois par palette (Day Bright, Day Black, Dusk, Night), et retrait des réglages faits contrôle par contrôle. C'est la cause de l'aspect inégal ; ne pas la corriger au cas par cas.
2. **Inspiré du VisionMaster, simplifié et harmonisé** (ETDEL, 15/11/2026 : « des carrés sur des carrés sur des carrés… ça peut se simplifier et s'harmoniser ; arrondir si on veut, mais petit rayon ») : garder ses couleurs (aubergine, valeurs vertes, libellés blancs ; `docs/recherches/ecdis_visionmaster_ft.md`), sa disposition et ses libellés. Changer :
   - **moins de cadres** : enlever les cases dans les cases ; une valeur n'a un fond en creux que si l'appareil l'y met pour la saisir ; ailleurs, libellé et valeur posés sur le fond du panneau, groupes séparés par un filet ou un espace, pas par un cadre de plus ;
   - mêmes marges, mêmes hauteurs de ligne et mêmes tailles de texte partout (peu de tailles), alignements réguliers ;
   - arrondi facultatif et petit (2 à 3 px) ; pas de dégradé, de relief ni d'ombre ajoutés ; un état de survol et d'appui lisible sur les boutons, sans plus ;
   - règles de cap du CID et barres plus fines, antialiasées ;
   - CID réagencé pour combler les vides (ETDEL, 14/11/2026) : groupes de hauteur adaptée, rien d'étiré à vide.
3. **Carte** : traits antialiasés (navire, vecteurs, route, ERBL, cibles), navire propre au trait fin, barre d'échelle et mentions au même soin. La symbologie S-57 reste celle d'aujourd'hui (règle 4 et question ouverte 6).
4. **Lisibilité d'abord** : contrastes au moins ceux d'aujourd'hui, Night aussi sombre (aucun blanc vif), cibles tactiles d'au moins 40 px là où elles l'étaient, rien de transparent sur la carte au-delà de la notice. Aucune police téléchargée.

## Périmètre d'écriture
`poste/ecdis/` ; `socle/carte_s57/` pour l'antialiasage seulement si le rendu partagé avec l'instructeur n'en souffre pas (dis-le). Rien ailleurs.

## Vérification
Import Godot sans erreur ; Phileas en rôle `ecdis` sans fenêtre ouverte sur l'écran d'ETDEL ; images par seconde au moins celles d'avant. Captures avant et après, mêmes vues, dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\style\` : vue d'ensemble dans les quatre palettes, Monitor Route, Main Menu, Chart Settings, fiche de cible, fenêtre des alertes.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_style.md`, rendu aussi en réponse, court : fichiers ; choix ; vérifications ; ce qu'ETDEL doit regarder.
