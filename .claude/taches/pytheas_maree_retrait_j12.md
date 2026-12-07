Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `environnement` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_j12`, branche `chantier/maree_j12` (depuis `main` b25af53). Python : `.venv\Scripts\python.exe` de la copie.

## But
Retirer le code de marée de J12 que plus rien n'emploie (`docs/10_physique.md`, « À faire » 0.28.0, puce « Marée et courant VE/ME ») : la marée harmonique datée, l'atlas, l'interpolation entre ports et le modèle synthétique, c'est-à-dire `[maree]` d'une zone (`_charger`, `maree_modele`, modèles « synthétique » et « harmonique »). Le moteur doit être plus petit, sans changer un seul résultat.

## Ce qui reste, à ne pas toucher
- **Marée fixe** : `maree_m` du scénario sur une zone (zone `essai`, `essai_monde`, banc d'essais), avec ZH + `maree_m` et un courant nul. C'est le cas 7 de `champs.py` et `_charger_monde`.
- **Marée d'un monde** : `pytheas/serveur/environnement/maree_monde.py`, l'évaluateur de Monde dans `pytheas/commun/maree.py` (`evaluation`, `decalage_pm`, `Fleuve`…), le réglage de l'instructeur, le radar et la publication `champs` / `marees`.

## À faire
1. **Inventaire d'abord**, rendu dans le compte rendu avant toute suppression. Pour chaque fonction, classe ou constante J12 de `pytheas/commun/maree.py`, `pytheas/serveur/environnement/champs.py`, `publication_champs.py`, `zone.py` et de tout autre fichier (grep `maree_modele`, `harmonique`, `synthetique`, `atlas`, `_charger`) :
   - qui l'appelle, dans le code et dans les tests ;
   - si une zone, un scénario ou une fiche l'emploie encore ;
   - si elle servirait à une marée **calculée d'après la date** de l'exercice (constantes harmoniques par port, prédiction datée, coefficient d'après une date). Si oui, dis précisément ce qu'elle fait et sur quelles données ; git la garde de toute façon.
2. **Retrait** de ce qui n'est employé que par J12, au plus juste. Les appels morts disparaissent ; les branches de code qui lisaient `[maree]` d'une zone refusent désormais ce bloc avec un motif clair, ou l'ignorent si aucun fichier livré ne le porte (dis lequel, et pourquoi).
3. **Protocole et fichiers d'autres propriétaires.** Si le retrait touche `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md` ou `exemples_protocole/` (par exemple `zone_maree_chaine.json`, ou un champ `maree` du message `zone`), **ne le change pas** : décris le changement voulu dans le compte rendu, avec ce que Phileas lit de ce champ (grep dans `D:\CLAUDE_CODE\_SIMU\Phileas`). Pour `pytheas/commun/zone.py` (tenu par l'orchestrateur du monde, session « pytheas »), fais de même si le changement dépasse la suppression d'un appel mort.
4. **Documents** : ne touche pas `docs/`. Dis quelles phrases de `docs/10_physique.md` § 5.8 et du « À faire » sont à mettre à jour.

## Contrôles
- Suite rapide de la copie entière, au vert. Si tu ne trouves pas la commande, cherche-la dans `README`, `pyproject.toml` ou `installation\`, et dis laquelle tu as lancée.
- Rejeu au bit près des sessions à marée fixe (`essai`, un scénario `essai_monde`) et d'une session `manche` à marée du monde. Sessions dans un dossier `essais_j12\` de la copie, jamais dans `Pytheas\enregistrements`.
- Banc KVLCC2 identique à `main`, hors temps de calcul.
- Empreintes des messages `zone`, `champs` et `marees` identiques avant et après sur `essai` et `manche`.
- Lignes retirées et lignes ajoutées, par fichier.

## Limites
Fichiers accordés : `pytheas/commun/maree.py`, `pytheas/serveur/environnement/`, `pytheas/serveur/publication_champs.py`, et les tests qui ne testent que le code retiré. Le reste, décris-le au lieu de le changer. Ni téléchargement, ni cabine, ni Phileas. Ports réseau, si besoin : TCP 47320, UDP 47321. N'arrête que tes propres processus. **Ne commite pas** : l'orchestrateur relit puis commite.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_retrait_j12.md`, 25 lignes au plus, inventaire compris, terminé par les références. Réponse finale : trois lignes.
