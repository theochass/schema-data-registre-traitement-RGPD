# Changelog

## Non publié

- Registre complet de la CNIL au format du schéma (`analyses/registre-cnil-complet/`) : 57 activités, dont 37 extraites automatiquement du PDF, contrôlé par l'intégration continue.
- README : le registre de la CNIL compte 57 activités, et non 56.
- Documentation du modèle Grist (`modele-grist/README.md`), avec trois captures d'écran prises après import dans Grist.

## 0.1.0 (2026-12-16)

Première proposition. 35 champs, dont 12 obligatoires.

- Périmètre obligatoire limité aux mentions de l'article 30 du RGPD (plus l'identifiant technique `activite_id`) ; les mentions tempérées par le texte (DPO, délais d'effacement, mesures de sécurité, précision des transferts) sont attendues et contrôlées par avertissement.
- Champs facultatifs repris de la structure des fiches du registre publié par la CNIL (version du 20 mai 2026) : base juridique, source, caractère obligatoire du recueil, décision automatisée, données sensibles, AIPD, droits, dates, statut.
- Champ `organisme_contact` distinct des coordonnées du responsable de traitement, pour couvrir l'article 30.2.a (sous-traitant).
- Règle « une ligne par responsable de traitement client » pour les lignes de sous-traitant.
- Script `validate.py` pour les règles conditionnelles non exprimables en Table Schema.
- Exemple de 20 activités issues du registre de la CNIL.
- Exemple fictif `exemple-fictif.csv` (organisme imaginaire, 16 activités) couvrant les cas absents du registre de la CNIL et toutes les valeurs des listes fermées.
- Exemple invalide `exemple-invalide.csv` (une erreur par type de contrôle) et intégration continue GitHub Actions.
- Modèle Grist conforme (`modele-grist/registre-traitements.grist`), avec les 20 activités de l'exemple.
- `validate.py` signale explicitement quand le contrôle Table Schema n'a pas pu être fait.
- `validate.py` lit correctement les cellules contenant des guillemets doublés (seul le séparateur est deviné).
- Analyse de la transposition dans le schéma de trois registres publiés sur data.gouv.fr (`analyses/transposition/`).
