<!-- ETDEL © 2026 — étude : porte d'écluse, état et signaux (Le Havre), 23/11/2026, lecture seule -->
# Porte d'écluse : état, sassement, signaux (étude)
Complète `ecluse_plans_eau_etude.md` (14/11/2026), dont le code n'a pas bougé : l'état de la porte n'existe toujours nulle part.

## 1. Le réel (Le Havre)
- **Demande et fonctionnement** (Guide du port, § 8.6, p. 34) : ouverture demandée par VHF 88 ou 83 ; STM secondaire François Ier pour François Ier ; PCC Vétillart pour Quinette de Rochemont, Vétillart et les ponts ; « les écluses fonctionnent en permanence ». Axe Vétillart / Quinette recommandé.
- **Quinette** : toutes portes ouvertes d'environ PM − 2 h à PM + 15 min ; alors seuls les navires de moins de 40 m passent, par manœuvre alternée des ponts amont et aval (même page). Le reste du temps, le sas fonctionne en sassement (portes amont et aval alternées). Les bassins à flot sont à niveau constant, pompés (Guide, p. 6 et 35) ; niveau non publié.
- **Signaux** (Guide, § 8.13, p. 40 ; chap. 9, p. 50) : mâts de signaux à la digue Nord, au pertuis Théophile Ducrocq, aux sas Quinette et François Ier et à l'entrée des autres ouvrages ; entrées, sorties et mouvements se font « conformément à la signalisation affichée » ; les ordres de la Capitainerie prévalent. Des feux seulement, de jour comme de nuit, depuis 1990 (article bateaux.com) : trois feux rouges fixes superposés = ne pas entrer ; trois verts = autorisé. Chaque sens a son signal.
- **Norme** : IALA R0111, signaux 1 à 5 (urgence, interdit, autorisé sens unique, deux sens, sur ordre) ; la disposition exacte des feux n'a pas été lue (PDF IALA non ouvert) : à confirmer avant tout affichage autre que 3 rouges / 3 verts.
- **Non trouvé en source ouverte** : texte du règlement particulier de police du Havre sur les écluses ; durée d'un sassement ; aspects de François Ier ; signal « sur ordre ». Cabine : feux du mât à vue, VHF 88/83 ; porte visible (ponts et vantaux). Précédent voisin, Honfleur : portes ouvertes de PM − 1 h 30 à PM, 4 mâts de feux, SAS VHF 9 (`docs/recherches/j12_environnement.md` § 3.3).
- **Décisions d'ETDEL déjà prises (14/11/2026, `docs/10_physique.md` § 5.8)** : porte à deux poses fixes sans animation ; fermée = contact qui arrête le navire ; signaux du mât : 3 rouges fermée, 3 verts ouverte ; sondes du bassin au zéro du port.

## 2. Le code
- `environnement/maree_monde.py` (l. 137-140) : niveau = max(marée à la porte, PM − 0,50), courant nul ; fonction pure du temps ; aucun état, aucune notion d'ouverte ou fermée. `plans_eau.json` : `regime`, `porte` [x, y].
- Réglage instructeur existant à copier : message `environnement`, champ `maree` {coefficient, port} (`commun/protocole.py` l. 1237 et 1901), appliqué au début d'un pas par `Monde.regler_maree` (`serveur/monde.py` l. 1001), journalisé et rejoué. Une porte commandée suit le même chemin, champ voisin `portes`.
- Publication : message `monde` (`serveur/publication.py` l. 773) porte déjà `feux` et `marques` par navire, niveau local par `maree` ; les feux du balisage sont joués côté Phileas depuis `balisage.json` (`socle/feux.gd`), sans état serveur. Aucun signal portuaire, aucun IALA/IPTS, aucun état de porte, dans Pytheas ni Phileas (recherche faite). Contact : obstacles de `physique/contact.py`, filtrables par état au pas.
- Un mât `SISTAT` existe au SHOM (604 849 / 471 288) ; il n'est pas encore dans `balisage.json`.

## 3. Options (chacune contient la précédente)
- **(a) Porte commandée.** Instructeur : bascule ouverte / fermée par porte (carte et liste, avec niveau amont et aval). Serveur : état `portes {id: 0|1}` dans `Monde`, journalisé comme la marée, publié dans `monde` et `etat` ; porte fermée = obstacle mince ; niveau du plan d'eau gardé (PM − 0,50), donc marche de niveau de part et d'autre, sans courant ni écoulement. Cabine : portes à deux poses et 3 rouges / 3 verts au mât (modèle à poser par Monde). Fichiers : `protocole.py`, `monde.py`, `maree_monde.py` (liste des portes dans `plans_eau.json`, Monde), `publication.py`, `contacts.py` ; Phileas : réseau, `passerelle_3d.gd` ou décor, panneau instructeur. Ampleur : moyenne (2 à 3 j), hors modèles 3D. Banc : rejeu au bit près, empreintes inchangées sans portes.
- **(b) Sassement automatique.** Règle d'état tirée de l'heure-marée : ouverte de PM − 2 h à PM + 15 min (Guide p. 34), sinon sassement, sans cycle visuel (porte fermée côté mer pendant que le sas se vide). État dérivé de τ et du coefficient, donc sans état d'intégration. Le niveau du sas passe d'un niveau à l'autre par rampe (vitesse ESTIMÉE, source absente) ; courant nul. Ajoute : `plans_eau.py` (fenêtre, rampe), 2 portes par sas, essais E1 à E8 de l'étude de 14/11. Ampleur : moyenne à forte (4 à 6 j). L'instructeur garde une dérogation (forcer). Ne se fait qu'avec une durée de sassement sourcée ou marquée `ESTIME`.
- **(c) Cycle complet avec VHF.** Demande VHF 88/83 à la vigie, accord, passage du signal, délais, trafic des autres navires (priorités d'entrée ou de sortie). Dépend d'un VHF simulé qui n'existe pas encore ; aux jalons postes (`docs/50_postes.md`). Ampleur : forte (plus d'une semaine), non recommandée maintenant.

## 4. Questions à ETDEL (avec défaut)
1. Option : (a) maintenant, (b) plus tard ? Défaut : (a).
2. La fenêtre d'ouverture sur la règle actuelle (PM − 0,50 m, 98 min avant à 85 à 117 min après, selon coefficient) ou le réel (PM − 2 h à PM + 15 min) ? Défaut : le réel, la porte restant commandable.
3. Signaux : seulement 3 rouges / 3 verts (décision du 14/11), François Ier identique, jusqu'à lecture de l'IALA R0111 ? Défaut : oui.
4. Porte fermée avec le navire pris dans la porte : fige à toute vitesse (déjà décidé) ; la marche de niveau visible à l'ouverture est acceptée ? Défaut : oui.

## Références
### Documents et URL utilisés
- HAROPA PORT, *Guide du port du Havre*, juin 2016, § 8.6, § 8.13, chap. 9 : https://www.haropaport.com/sites/default/files/media/downloads/guide_du_port_du_havre.pdf
- Bateaux.com, *Trois feux rouges superposés à l'entrée du port* : https://www.bateaux.com/article/44426/trois-feux-rouges-superposes-a-l-entree-du-port-j-entre-ou-non
- IALA, signaux de trafic maritime (signaux 1 à 5), R0111 : https://www.iala.int/?p=24011
- `CLAUDE.md` ; `docs/00_cadre.md` ; `docs/10_physique.md` § 5.8 ; `docs/30_monde.md` § 7.12.1 ; `docs/recherches/j12_environnement.md` § 3.3 ; `.claude/taches/journal/ecluse_plans_eau_etude.md` ; code : `maree_monde.py`, `protocole.py`, `monde.py`, `publication.py`.
### Documents utiles
- IALA R0111 (aspects exacts) ; règlement particulier de police du port du Havre (HAROPA / préfecture) ; SHOM, Instructions nautiques Le Havre ; pas trouvés : https://haropaport.com/sites/default/files/media/downloads/document_de_reference_rfp_du_havre_2025.pdf (non lu).
