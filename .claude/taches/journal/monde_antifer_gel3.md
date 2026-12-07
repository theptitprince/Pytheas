<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_gel3 (agent monde_s57) -->
# Antifer, gel 3 proposé sur les défauts, non validé par ETDEL (agent monde_s57, 20/11/2026)
Défauts retenus pour `docs/30_monde.md` ; chacun reste dans les « Questions ouvertes ». Ils étaient déjà au maître et dans la fiche de 3541f3d :
- Pub 114 en écart (8720 : hauteur et portées ; 8724 : hauteur ; 8704 : secteurs) : on garde le SHOM.
- Feu de secours de « Berth 3 » (CATLIT 17) et F.Vi 8712 et 8716 : non entrés tant que le SHOM ne les porte pas.
- Postes Berth 2 (Est) et Berth 3 (Ouest), CATSPM 52 ×6 et 16, ANT-OBSTRN-0001 : entrés comme propositions `ecart`.
- Têtes des 4 ducs-d'Albe du SHOM à 11,2 m NM, `# ESTIME` (foyer de leur Fl(2)Bu).
- Sommet du phare à 135,40 m NM, mesuré au MNS LiDAR HD, qui le voit (le SHOM donne 151,2).
- Hauteurs des feux de l'alignement : celles du SHOM (116,2 et 138,2 m NM), sans correction.
**Palier** : au maître, `ANT-OBSTRN-0002` reprend la sonde du SHOM, 16,23 m (`ecart` levé). `fonds` abaisse le MNT sous elle : une poche de 25 m à 16,24 m dans le palier de 10 m, reliée au fond de 15 m à l'Ouest. `navigation` (sans `--ecraser`) passe ses 17 contrôles, dont « 3 épaves et obstructions au-dessus du fond », et garde 16,23 m. Isobathe 10 m face à la carte : 4,7 / 9,1 m (avant : 4,7 / 9,0) ; écart maximal 35,8 m, au droit de la poche (lecture de la vue). Limite : un `navigation --ecraser` lancé sur l'ancien MNT remonterait la sonde.
**Exporteur** : correctif de 6d2ed72 porté (`objets_maitre`, +4/−1). XX4ANAPP est écrite, avec les 4 MORFAC porteurs de feu.
**Chaîne** : navigation, fonds, dérivés, exporteur, deux passes, toutes à code 0. Maître `a0155d21…`, MNT `eb1707d2…`, XX5ANTIF `b26458ed…`, XX4ANAPP `a9111ca4…`, CATALOG `6aebcf34…` : mêmes octets aux deux passes. Les dérivés ne diffèrent que par l'horodatage GPKG : contenu égal entre les passes 2 et 3. `releve_carte --cellule` passe (aucun estran hors du plan), `apercu` passe.
**Vues** : `captures\monde_antifer\gel3_defauts\` (17 fichiers), dont `obstrn_0002_mnt_avant_apres.png`, `xx5antif_obstrn_0002_digue_tete.png` et `xx4anapp_appontement_ducs_feux.png`.
**Non fait** : étape 7, OpenCPN, `generer` et `donnees_moteur` (monde 3D non refait), recopie dans `geo_monde`, repère `antifer-gel-3` (attend la validation d'ETDEL).
