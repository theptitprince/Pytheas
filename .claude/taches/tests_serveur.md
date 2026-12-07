Tâche : écrire les tests du serveur de Pytheas (salle, droits, prise de commande, sessions). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_tests.md` (principe, où, comment, ce que tu rends).

Ton dossier : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\serveur\`. Consigne de référence : `docs/50_postes.md` § 10.2, § 10.3, § 11.1, § 11.8, § 11.10, § 11.11, § 11.12, § 12 ; `docs/00_cadre.md` § 4.2 et § 4.4.

Ces tests passent par le vrai réseau : une fixture lance le serveur en sous-processus sur des ports libres (`.venv/Scripts/python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --sans-nmea --port-tcp 0 --port-udp 0 --cle-fichier <tmp_path>/cle.txt`, plus `--sans-journaux` ou `--enregistrements <tmp_path>` selon le test ; le port se lit sur la ligne `PRET tcp=… udp=…` de sa sortie) et l'arrête à la fin. Un petit client du protocole (bonjour, lecture des lignes jusqu'à `salle`, envoi d'un message et attente de l'`accuse` ou de l'`erreur` qui porte son `id`) vit dans ton `conftest.py` ; le protocole est décrit dans `pytheas/commun/PROTOCOLE_RESEAU.md`.

À couvrir, une exigence par test :
- Rôles : cabine et instructeur seulement ; clé du poste instructeur exigée ; version du protocole refusée si elle diffère.
- § 10.2 : le poste instructeur ne conduit jamais un navire conduit par une cabine (ordres et prise de commande refusés).
- § 11.8 : seules les fenêtres qui conduisent donnent des ordres ; une fenêtre de vue ou d'instrument est refusée, pour les ordres comme pour la prise de commande.
- § 11.12 : prise de commande organe par organe (groupes du navire ; vacant au départ ; ordre refusé pour un groupe non tenu ; un groupe pris par une autre fenêtre change de main ; la tout-en-un tient tout ; fermeture du poste : groupe vacant ; message `etat_commande`).
- § 11.1 : la tout-en-un est exclusive.
- § 10.2 et § 11.11 : disposition des cabines figée pendant que le monde est chargé.
- § 11.10 : une fenêtre de cabine ne reçoit que ce que voit ou mesure son poste (contenu du message `salle` reçu par une cabine).
- § 10.2 : déroulé (préparation, lancer, pause, reprise) ; trafic ajouté, déplacé puis retiré en pause : le serveur continue à la reprise.
- § 10.3 : une session est archivée dans le dossier des enregistrements ; elle se rejoue identique au bit près (`python -m pytheas.outils.rejouer <session> --sans-trace-fine`, `@pytest.mark.lent`) ; le journal note l'empreinte de la zone et des navires ; les sessions ne sont pas effacées d'office.

D'autres agents corrigent en ce moment `reseau.py`, `monde.py`, `salle.py`, `journaux.py` sur plusieurs de ces points : écris les tests d'après la consigne, relance tout une fois à la fin, et rapporte ce qui échoue encore sans toucher au code (xfail strict avec le § si l'écart est net).
