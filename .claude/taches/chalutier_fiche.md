<!-- ETDEL © 2026 — tâche : fiche du chalutier de 20 m mise d'accord avec son modèle reçu -->
# Fiche `peche_chalutier_20m` d'accord avec le modèle reçu

Tu es l'agent `navires` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\navires.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/40_navires.md` (l. 198 et « À faire » 0.30.0) et le relevé `.claude\taches\journal\navires_chalutier_franc_bord.md`). Personne pour te répondre : ETDEL a dit « fais au mieux » ; décide et note chaque choix au compte rendu.

**Copie de travail, la seule où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\chalutier` (Pytheas, branche `chantier/chalutier`, depuis `main`). Rien dans `Pytheas`, `chantiers\pyramide`, les `*_phileas`, `_SIMU_ESSAI`. **Attention** : `modele_importe.glb` et `manifeste.json` des navires sont des liens durs partagés avec `main` et sept chantiers : ne les réécris jamais en place (pas de ré-import ici). Ne touche qu'à `navires\peche_chalutier_20m\navire.toml` de la copie (fichier suivi par git : vérifie que ce n'est pas un lien dur avant d'écrire, `fsutil hardlink list`). Port 47300 occupé par une cabine d'ETDEL : autre port pour tout serveur d'essai. Aucun commit, pas de `git stash`, aucun téléchargement. Jamais `python` ni `py` nus : `.venv\Scripts\python.exe` depuis la racine de la copie, `PYTHONPATH` fixé à la copie, `pytheas.__file__` contrôlé.

## Écarts relevés (fiche contre modèle reçu posé, échelle × 1,4016, flottaison au trait de peinture 2,18 m au-dessus du point le plus bas)
- `d` = 2,8 m (« ESTIME : tirant d'eau du modèle reçu ») ; le modèle ne cale que 2,18 m sous son trait au point le plus bas.
- `[silhouette] franc_bord` = 1,5 m ; pont du modèle à 1,10–1,15 m au milieu.
- `chateau_arriere` = −9 m ; timonerie du modèle dès −0,3 m (vérifie ce que `chateau_arriere` désigne dans le gabarit `peche` et dans `docs/40_navires.md` avant de le changer : arrière du château ou du shelter).
- `haut_flanc_milieu` = 2,72 m au manifeste (≈ 1,8 m mesuré) : manifeste produit par l'outil, **ne pas le retoucher** ; dis seulement d'où vient l'écart.

## À faire
1. Mesure toi-même sur le modèle posé (lancers verticaux, comme le relevé) : tirant d'eau à la quille hors appendices (talon, safran, hélice exclus) au milieu et à l'arrière, pont et pavois. Le relevé a pu prendre un appendice pour le point le plus bas : vérifie.
2. Mets la fiche d'accord avec le modèle : `d` (et tout ce qui en découle : `deplacement_volume`, masses, coque, résistance calée, safrans, vent si les surfaces changent) par `pytheas.outils.estimer_navire peche_chalutier_20m` sur la copie, **jamais à la main** ; `franc_bord`, `chateau_arriere` d'après la mesure. Chaque valeur : source ou `# ESTIME` avec méthode. Aucun coefficient publié touché. Si la mesure montre que d = 2,8 m est juste (tirant d'eau à la quille arrière par exemple), garde-le et dis pourquoi.
3. Pilote : `python -m pytheas.banc_essais --regler-pilote peche_chalutier_20m` si la fiche physique change.
4. Contrôles : `python -m pytheas.banc_essais --navire peche_chalutier_20m --rapport --sortie enregistrements\rapports\chalutier_20m_fiche` (note avant/après des grandeurs clés : vitesse en route libre au régime max, diamètre tactique, arrêt) ; serveur 10 s sur le scénario `pytheas\banc_essais\scenarios\manche_chalutier_maquette.toml` s'il existe dans la copie (sinon sur la zone `essai` avec ce navire), autre port ; suite rapide `-m pytest -m "not lent" -q -p no:cacheprovider` (les tests sont dans `_SIMU\Pytheas\tests` ; la copie n'a pas de `tests\` : lance ceux de `main` contre le code de la copie et dis lesquels échouent pour une raison de chemin).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\chalutier_fiche.md`, 20 lignes au plus : mesures, valeurs avant/après et leur source, ce que la physique change (banc avant/après), fichiers touchés, contrôles, douteux, références en fin. Réponse finale : cinq lignes au plus.

## Références
Utilisés : `.claude\taches\journal\navires_chalutier_franc_bord.md` ; `docs/40_navires.md`. Utiles : `docs/10_physique.md` (§ 5.13, banc) ; Baird Maritime (*Crystal River*, *Faithful*), source déjà citée par la fiche.
