Débit de Vernon (Hub'Eau, QmnJ, H3200001) mis au registre.
- telecharger.py : jeu `hubeau_debit_vernon`, un fichier JSON (21/10 au 20/11/2026), téléchargé dans Monde\sources\telechargements (62 enregistrements, deux par jour, mêmes valeurs).
- registre.csv : ligne ajoutée (Licence Ouverte 2.0, 24006 octets, sha256 43929f82...), contrôles de telecharger.py passés.
- Vérification : 26/10 = 190 492 l/s (190,492 m³/s, arrondi 190,5), 03/11 = 139 498 l/s ; 02/11 = 137 584 l/s : aucun écart avec le code.
- maree_cours_eau.py : commentaire (l. 87-90) cite le jeu du registre, aucune valeur changée ; relancé, maree/fleuves.json identique au sha256 (plans_eau.json inchangé).
- Choix : bornes de date en date_debut_obs_elab / date_fin_obs_elab, size=100.

Références : docs/30_monde.md ; sources/registre.csv ; outils/monde_socle/maree_cours_eau.py ; https://hubeau.eaufrance.fr/api/v2/hydrometrie/obs_elab
