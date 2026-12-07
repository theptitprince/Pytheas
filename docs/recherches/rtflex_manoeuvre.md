<!-- ETDEL © 2026 — note de source : montée en allure d'un deux-temps en manœuvre, d'après les manuels d'installation des moteurs RT-flex de WinGD -->
# Deux-temps en manœuvre : ce que dit le constructeur (RT-flex, WinGD)

Recherche faite le 17/11/2026 sur la remarque d'ETDEL du 16/11/2026 : « les moteurs deux temps devraient avoir des courbes de montée en allure plus rapides pour la manœuvre. On ne peut pas fouetter. » Piste donnée par lui : les moteurs RT-flex, très répandus. **Rien n'est codé ni réglé** : cette note sert à la tâche de la reprise (`docs/10_physique.md`, « À faire », deux-temps en manœuvre).

## Source lue
Manuels d'installation (*Marine Installation Manual*) de Winterthur Gas & Diesel (WinGD, ex-Wärtsilä), chapitre 5 « Engine Automation », § 5.4.2 « Recommended manoeuvring characteristics » :
- RT-flex58T-E, édition 2020-06, pages 5-9 à 5-11 : figure 5-5, tableau 5-2 (hélice à pas fixe), figure 5-6, tableau 5-3 (pas variable) ;
- RT-flex50DF, édition 2020-07, même paragraphe, pages 5-8 et suivantes.

Les deux manuels ont été lus en entier pour ce paragraphe ; leurs fichiers ne sont pas gardés dans le projet.

## Ce que le manuel dit
- Toute variation de puissance est limitée par un taux de variation, qui tient compte des temps de montée et de descente en température. La manœuvre se fait de « Full astern » à « Full ahead » ; au-delà, la puissance monte jusqu'à 100 % par un programme de charge.
- Pour une hélice à pas fixe, le programme de montée et de descente en régime est dans le système de commande du moteur ; pour une hélice à pas variable, le chantier le met dans la commande de propulsion.
- Une baisse de charge peut se faire en moitié moins de temps que les valeurs du tableau.

### Hélice à pas fixe (tableau 5-2)

| Cran | Régime, % du régime nominal (CMCR) | Puissance, % | Temps de montée recommandé, par cran | Temps minimal |
| --- | --- | --- | --- | --- |
| Dead slow | 25 à 35 | 1,5 à 4,5 | 0 | 0 |
| Slow | 35 à 45 | 4 à 9 | 0 | 0 |
| Half | 45 à 55 | 9 à 17 | 0,1 min (6 s) | 0,1 min |
| Full (manœuvre) | 60 à 70 | 22 à 34 | 0,5 min (30 s) | 0,5 min |
| Full sea 1 | 92 | 78 | 15 min (RT-flex58T-E) ; 12 min (RT-flex50DF) | 12 min ; 9 min |
| Full sea 2 | 100 | 100 | 32 min ; 24 min | 24 min ; 18 min |

Les crans de manœuvre et leurs temps sont les mêmes dans les deux manuels ; seuls les temps du programme de charge au-delà de « Full » diffèrent. Les mêmes crans valent en arrière (figure 5-5).

### Hélice à pas variable (tableau 5-3)
Mêmes crans, exprimés en puissance (1,5 à 4,5 %, 4 à 9 %, 9 à 17 %, 22 à 34 %, puis 78 % et 100 %), avec les mêmes temps : 0, 0, 0,1 et 0,5 min en manœuvre.

### Zone de régime interdite
Quand les vibrations de torsion imposent une zone de régime interdite, elle se franchit vite : l'objectif courant est 30 s au plus, avec une réserve de puissance d'au moins 10 % à sa borne haute (chapitre 6 du manuel, vibrations).

## Ce que cela veut dire pour le modèle
- **Dans la plage de manœuvre, le constructeur n'impose presque aucune attente** : rien pour Dead slow et Slow, 6 s pour Half, 30 s pour Full. Le programme de charge lent ne commence qu'au-dessus de « Full » de manœuvre, soit 60 à 70 % du régime nominal (22 à 34 % de la puissance).
- **Le modèle suit désormais le tableau 5-2** (`docs/10_physique.md` § 5.4 et § 5.13, E4-17) : la consigne de régime des deux-temps réversibles est bornée par plage (sans attente jusqu'à 45 %, 6 s pour Half, 30 s pour Full de manœuvre), à la place du premier ordre de 50 s du KVLCC2 (`constante_temps_consigne_s`, retiré).
- **Le programme de charge commence à 70 % du régime MCR spécifié**, à la sortie de la plage de manœuvre, et non plus à 90 % : 15 min de 70 à 92 %, puis 32 min de 92 à 100 % (RT-flex58T-E, retenu par ETDEL pour les sept navires) ; une baisse suit le programme à l'envers en moitié moins de temps. Le tableau du RT-flex50DF (12 et 24 min) n'est pas appliqué.

## Ce que le manuel ne donne pas
- La durée d'un lancement à l'air et le temps que met la ligne d'arbres à prendre son régime à l'intérieur d'un cran : cela dépend de l'inertie de la ligne et des limiteurs de combustible (air de balayage, couple), absents de ce paragraphe.
- Aucune valeur en tours par minute par seconde.

Pour ces points, les sources à chercher à la reprise sont le manuel d'exploitation du moteur (*Operation Manual*, sur le même site), des essais à la mer publiés, et les valeurs d'ETDEL, qui priment.

## Références
### Documents utilisés
- Winterthur Gas & Diesel Ltd. *Marine Installation Manual RT-flex58T-E*, édition 2020-06, § 5.4.2, tableaux 5-2 et 5-3, figures 5-5 et 5-6 ; chapitre 6, zone de régime interdite. https://wingd.com/en/documents/rt-flex58t-e/engine-installation/mim/marine-installation-manual-(mim)
- Winterthur Gas & Diesel Ltd. *Marine Installation Manual RT-flex50DF*, édition 2020-07, § 5.4.2. https://wingd.com/en/documents/rt-flex50df/engine-installation/mim/marine-installation-manual-(mim)
- `Pytheas/navires/kvlcc2/navire.toml`, `[machine.dynamique]` ; `docs/10_physique.md` § 5.4.

### Documents utiles
- Winterthur Gas & Diesel Ltd. *Operation Manual RT-flex50DF*. https://www.wingd.com/en/documents/rt-flex50df/engine-operation/operation-manual-(om)
- Mizythras P., Boulougouris E., Theotokatos G. (2017). Numerical study of propulsion system performance during ship acceleration. *Ocean Engineering*. https://strathprints.strath.ac.uk/62593/1/Mizythras_etal_OE_2017_propulsion_system_performance_during_ship_acceleration.pdf
- Kongsberg Maritime, AutoChief 600, fiche du produit (crans du télégraphe). https://www.kongsberg.com/maritime/products/positioning-and-manoeuvering/autochief-600
