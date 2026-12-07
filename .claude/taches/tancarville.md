<!-- ETDEL © 2026 — tâche tancarville (agent monde_socle) -->
# Tancarville (question 77) : profondeurs publiées du canal et de l'avant-port Sud

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\tancarville`, branche `chantier/tancarville`.

## Décision (ETDEL, par l'orchestrateur général, 30/11/2026)
Appliquer la source publiée, la Pub 191 (NGA, 20e éd., 2022, § 5.12, p. 157 imprimée ; `Monde\sources\telechargements\msi_nga\Pub191bk.pdf`, jeu `msi_nga_pub191`) :
- « The S lock is 200m long and 23.8m wide with a depth of 3m over the sill » ;
- la Nord : 0,4 m sur le seuil ;
- « Between these berths and the locks at Tancarville the maximum permitted draft is 3.5m ».
Le zéro n'est pas nommé : note ta lecture en `# ESTIME`, sur le modèle de Newhaven dans `base_hastings.toml`.

## À faire, dans `config/zones/base.toml`
1. **Canal** : `[eau].biefs."relation/1742700"` porte aujourd'hui `mouillage = 10.54`. Remplace par la valeur publiée, avec ta lecture du tirant d'eau de 3,5 m (mouillage = tirant d'eau + pied de pilote, ou tirant d'eau seul). Écris la méthode en `# ESTIME`.
2. **Avant-port Sud** : un `[[fonds.chenaux]]` de la Seine (vers 630 200 / 470 800 Lambert, à convertir en WGS84) jusqu'à la porte HBF-PORTE-0006 (629 601 / 470 741), profondeur 3,0 m, largeur ESTIME (au plus celle de l'écluse, 23,8 m), source Pub 191.
3. **Seuils** : regarde si la Nord (0,4 m sur le seuil) et la Sud (3 m) sont tenues par le fond du bief et de l'avant-port. Ne change que ce que la source dit.
4. **Seconde source ouverte** pour recouper : HAROPA (Guide du port, consignes du port de Rouen ou du Havre), VNF (canal de Tancarville, gabarit, tirant d'eau autorisé), avis à la batellerie. Cite ce que tu trouves, et dis où elle concorde ou diffère.
5. **Essai court** : `base_fonds --zone base` une fois, sans reporter l'empreinte (je la reporterai à la fusion). Donne :
   - les mailles changées, dans le canal, dans l'avant-port et ailleurs (attendu : 0 ailleurs) ;
   - la cote au droit de HBF-PORTE-0006 avant et après.
   La chaîne complète de `base` (dérivés, XX3SEINE) attend mon signal.
6. **La porte HBF-PORTE-0006** (`havre_bassins.toml`) : propose, sans le faire, de lui rendre `cabine = true` si le seuil publié est tenu. Le catalogue ne passe toujours pas avec 3,5 m de tirant d'eau.
