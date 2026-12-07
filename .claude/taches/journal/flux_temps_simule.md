Flux NMEA et AIS cadencés sur le temps simulé — rapport

Fichiers modifiés
- `pytheas/commun/nmea.py` : `phrases_a_emettre(mesures, debut, fin, dt, …)` ; une phrase est due si un multiple de sa période en pas tombe dans l'intervalle (debut, fin] ; elle part une fois, avec la mesure du pas `fin` (seul appelant : flux.py).
- `pytheas/serveur/flux.py` : `Flux.dernier_pas` remplace `echeance` ; chaque publication porte l'intervalle (pas de la publication précédente, pas de l'instantané) ; en pause l'intervalle est vide, donc rien ne part ; si le temps revient en arrière, tout est dû et les échéances AIS repartent. Les échéances AIS (message 1 et message 5) sont comptées en pas ; `_suivante` cale l'échéance suivante sur l'échéance prévue, pour que la période ne dérive pas quand une publication couvre plusieurs secondes. Canal AIS alterné A/B à chaque message 1 (avant, toujours A à ×1). Le compteur `n:` n'a pas changé.
- `pytheas/commun/PROTOCOLE_RESEAU.md` (§ NMEA) : la phrase sur les périodes est réécrite (temps simulé, pause, limite d'une phrase par publication).

Pause : avant, les échéances suivaient l'horloge du PC et les capteurs réémettaient leurs valeurs figées (GGA 1 fois/s d'horloge, AIS compris). J'ai décidé : aucune phrase en pause, parce que le temps simulé ne passe pas (décision d'ETDEL : les cadences se comptent sur l'heure du serveur). Seule la publication qui suit la mise en pause porte les phrases dues au dernier pas joué.

Vérification sur un serveur réel (scénario essai_eflexer_petits_fonds, `--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea`) avec un client instructeur et une fenêtre `ecdis` abonnée en UDP, en 4 phases : ×1 12 s, ×4 12 s, ×20 25 s, pause 4 s, puis reprise à ×1. Même essai avec le code d'avant pour comparer.
- ×1 : GGA/DPT/ZDA à 1,000 s, MWV/VBW à 0,500 s, XDR à 0,200 s, HDT à 0,103 s (simulées) ; AIS msg 1 à 10,0 s. Mêmes types de phrases qu'avant, mêmes comptes à ±2 près (10 Hz : 118 contre 120, quand l'horloge saute une publication).
- ×4 : GGA en moyenne toutes les 0,992 s (0,80 à 1,24 s ; avant : 4,0 s) ; âge GPS au plus 1,24 s (avant : 4,04 s, 89 états sur 113 avec un âge supérieur à 1 s) ; AIS à 10,0 s (avant : un seul message en 12 s).
- ×20 : tout part à chaque publication, soit toutes les 2,00 s simulées (avant : GGA toutes les 20 s, AIS toutes les 200 s) ; âge GPS au plus 2,36 s, donc sous le seuil de 3 s ; AIS msg 1 en moyenne à 10 s (8 à 12 s), msg 5 émis.
- Pause : 17 phrases (la publication qui suit la mise en pause), puis aucune ; avant : 250. Reprise : cadences de ×1.
- Compteur `n:` : aucun saut sur les 9 sources, aux trois accélérations et en pause.

Ce qui reste
- À ×20, GGA, DPT, HDT… sortent toutes les 2 s simulées et non à leur période : la publication part toutes les 0,1 s d'horloge depuis un seul instantané. Une phrase ne peut donc pas sortir plus d'une fois par publication sans répéter la même mesure (même heure ZDA). Je ne l'ai pas fait, parce que cela inventerait des mesures. Même limite pour les phrases à 10 Hz dès ×2. Pour tenir les cadences jusqu'à ×20, il faut des mesures prises dans le temps du monde : le thread physique garderait, entre deux publications, les instantanés des pas dus (`publication.py` et `reseau.py`, hors de mon périmètre). La décision revient à l'agent principal.
- `reseau.py` passe encore `Flux(self.periode_etats)` ; l'argument n'est plus lu (`del periode`) et il faut le retirer de `reseau.py`, hors de mon périmètre.
- Godot non lancé : l'effet sur le FE-700 (« fond perdu ») n'a pas été vérifié dans Phileas ; il est seulement déduit de l'âge mesuré (au plus 2,36 s).
