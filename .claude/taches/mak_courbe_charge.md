<!-- ETDEL © 2026 — tâche : lecture de la courbe de prise de charge du guide MaK VM 43 C (mode combiné) -->
# Courbe MaK « combinator min. speed = 70 % » : la trouver et la lire

Tu es l'agent `propulsion` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\propulsion.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règle 9). **Recherche seulement : aucun fichier de code ni de fiche modifié.** Personne pour te répondre : décide et note tes choix.

**Contexte** : la montée en allure des quatre-temps en mode combiné (E-Flexer et ferries à pas variable) attend la loi de prise de charge du constructeur. Relevé et choix : `.claude\taches\journal\quatre_temps_releve.md` (l. 201, 215, 223, 237, 240) ; `docs/10_physique.md`, « À faire » 0.30.0. ETDEL (22/11/2026) : « tu te débrouilles, si tu as une courbe MaK tu la lis ». La figure « Loading conditions at operating temperature » du *Project Guide VM 43 C Propulsion* (Caterpillar Motoren / MaK, 09.2008, § 4, p. 6-7) porte trois courbes (Emergency loading ; Loading with constant speed ; Loading with combinator min. speed = 70 % nominal speed), graduations 0, 45, 50, 60, 300 s et 0, 25, 50, 70, 75, 100 % ; le texte seul ne dit pas quelle courbe passe par quel temps.

## À faire
1. Trouve une version lisible de cette figure en ligne (site Caterpillar/MaK de préférence, sinon copie tierce déjà citée : https://pdfcoffee.com/project-guide-mak-vm-43-c-propulsion-pdf-free.html ; autres guides MaK M43C ou VM 43 C de la même famille admis, édition notée). Lecture en ligne seulement (WebFetch, page de texte ou d'image servie par le site). **Aucun téléchargement de fichier sur le disque** : si la figure ne se lit qu'en téléchargeant un PDF, arrête-toi et rapporte l'URL, le nom du fichier et sa taille annoncée, pour qu'ETDEL l'autorise.
2. Si tu la lis : pour la courbe « combinator min. speed = 70 % », les points (temps en s, charge en %) jusqu'à 100 %, et le même relevé pour « constant speed » et « emergency » ; dis comment tu as tranché quelle courbe est laquelle. Compare au programme actuel du modèle (60 → 100 % en 450 s, `navires/ferry_eflexer/navire.toml` `[machine.dynamique]`, lu dans `D:\CLAUDE_CODE\_SIMU\Pytheas`) et propose la loi, sans l'appliquer.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\mak_courbe_charge.md`, 15 lignes au plus : où la figure a été lue (URL, page, édition), points relevés, incertitude de lecture, comparaison au modèle, loi proposée, ou ce qui bloque ; références en fin. Réponse finale : quatre lignes au plus.

## Références
Utilisés : journal `quatre_temps_releve.md` ; `docs/10_physique.md`. Utiles : `docs/recherches/ferry_eflexer_estime.md` (moteurs MaK M43C).
