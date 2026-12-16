# Schéma « Registre des activités de traitement » (version publiable)

Spécification tabulaire ([Table Schema](https://specs.frictionlessdata.io/table-schema/)) permettant à tout organisme de publier en open data la partie communicable de son **registre des activités de traitement de données à caractère personnel**, prévu à l'article 30 du RGPD.

- Schéma : [`schema.json`](schema.json)
- Script de contrôle : [`validate.py`](validate.py) (Table Schema + règles conditionnelles)
- Exemple valide : [`exemple-valide.csv`](exemple-valide.csv) (20 activités reprises du registre publié par la CNIL, version de mai 2026, sur 5 domaines)
- Exemple fictif : [`exemple-fictif.csv`](exemple-fictif.csv) (16 activités d'une communauté d'agglomération et d'un CIAS imaginaires, séparateur `;`) : il illustre tout ce que le registre de la CNIL ne contient pas (responsable conjoint, sous-traitant avec une ligne par client, représentant dans l'Union, AIPD, activité supprimée, plusieurs organismes dans un même fichier) et utilise toutes les valeurs des listes fermées
- Exemple invalide : [`exemple-invalide.csv`](exemple-invalide.csv) (une erreur volontaire par type de contrôle, pour tester les validateurs)
- Registre complet de la CNIL : [`analyses/registre-cnil-complet/`](analyses/registre-cnil-complet/) (les 57 activités du registre publié par la CNIL au format du schéma : 20 saisies à la main, 37 extraites automatiquement du PDF, avec la méthode et sa fiabilité)
- Analyse : [`analyses/transposition/`](analyses/transposition/) (transposition dans le schéma de trois registres publiés sur data.gouv.fr par la Ville de La Rochelle, la Région Île-de-France et la Mairie de Toulouse : ce qui passe, ce qui manque, ce qui ne rentre pas, et les pistes pour le schéma)
- Modèle Grist : [`modele-grist/registre-traitements.grist`](modele-grist/registre-traitements.grist) (registre interne conforme, qui produit le fichier publiable sans ressaisie ; [documentation et captures d'écran](modele-grist/README.md))
- Version : 0.1.0, statut : **proposition**, ouverte à la discussion
- Contact : par [*issue*](https://github.com/theochass/schema-data-registre-traitement-RGPD/issues) sur ce dépôt

## 1. Pourquoi un schéma ?

### Une obligation universelle, des publications hétérogènes

Tout organisme traitant des données personnelles tient un registre (article 30 du RGPD). Plusieurs organismes publics le publient déjà, chacun dans son format : la CNIL (PDF de fiches, 57 activités), la Région Occitanie (export tabulaire de son portail open data, limité aux traitements au service du public), le secrétariat général du ministère de l'Écologie (PDF), des communes et EPCI. Ces publications ne sont ni comparables ni agrégeables.

Un schéma commun permet :

- aux **organismes** de partir d'un modèle éprouvé (celui de la CNIL) plutôt que de concevoir le leur, et d'automatiser la publication à partir de leur outil de registre ;
- aux **citoyens, journalistes, chercheurs et DPO** de comparer les pratiques (durées de conservation, bases légales, transferts, recours à des sous-traitants) d'un organisme à l'autre ;
- aux **éditeurs d'outils de registre** (logiciels DPO, Grist, tableurs) de proposer un export standard.

### Fondements juridiques

| Texte | Portée pour ce schéma |
|---|---|
| RGPD, art. 30 | Contenu minimal du registre (champs obligatoires du schéma) et obligation de tenue à jour. |
| RGPD, art. 13 et 14 | Informations dues aux personnes ; la CNIL les intègre à son registre publié, le schéma les reprend. |
| CRPA, art. L312-1-1 | Publication en ligne, par les administrations de plus de 50 agents, des documents administratifs qu'elles détiennent et des bases de données mises à jour régulièrement. |
| CRPA, art. L311-5 et L311-6 | Limites : secrets protégés (sûreté, défense, enquêtes, secret des affaires, vie privée). Ils justifient qu'un organisme **exclue certaines activités ou en allège la description** dans la version publiée. |
| Doctrine CNIL | Modèle de registre, recommandation d'enrichir le registre pour en faire un outil de pilotage (base légale, AIPD, données sensibles). |

Le schéma ne crée aucune obligation nouvelle. Il décrit comment structurer ce qu'un organisme **choisit** de publier de son registre.

## 2. Ce que le schéma décrit, et ce qu'il ne décrit pas

- **Une ligne = une activité de traitement**, au sens où la CNIL l'entend (« gestion des demandes des usagers », « recrutement », « vidéoprotection »), et non une application ou un fichier.
- Le fichier contient **la version publiable** du registre. Le registre interne peut comporter davantage de colonnes (référent métier, applications support, incidents, niveau de risque, pièces justificatives) : elles n'ont pas vocation à être publiées et ne figurent pas dans le schéma.
- Le fichier ne contient **aucune donnée personnelle individuelle** : uniquement des catégories. Les coordonnées du responsable de traitement et du DPO doivent être des adresses fonctionnelles ou des URL, pas des noms de personnes.
- Les **mesures de sécurité** restent au niveau d'une description générale (référence à la PSSI, principes), jamais à celui de dispositifs techniques précis.
- Les deux registres de l'article 30 (responsable de traitement, art. 30.1 ; sous-traitant, art. 30.2) peuvent coexister dans le même fichier grâce au champ `qualite`. Pour une ligne `qualite = sous_traitant`, **une ligne par responsable de traitement client** : `responsable_traitement_nom` et `responsable_traitement_contact` désignent ce client, `organisme_nom` et `organisme_contact` le sous-traitant lui-même. Cela conserve la structure « par responsable de traitement » exigée par l'article 30.2.

### Périmètre obligatoire : l'article 30, rien de plus

Les champs obligatoires du schéma sont strictement les mentions de l'article 30, plus un identifiant technique (`activite_id`) indispensable à un fichier tabulaire :

| Article 30 | Champ obligatoire |
|---|---|
| 30.1.a / 30.2.a : nom et coordonnées de l'organisme et du responsable de traitement | `organisme_nom`, `organisme_contact`, `responsable_traitement_nom`, `responsable_traitement_contact` |
| 30.1 / 30.2 : registre du responsable ou du sous-traitant | `qualite` |
| 30.1.b / 30.2.b : finalités, catégories de traitements | `activite_nom`, `finalites` |
| 30.1.c : catégories de personnes et de données | `personnes_concernees`, `categories_donnees` |
| 30.1.d : catégories de destinataires | `destinataires` |
| 30.1.e / 30.2.c : existence de transferts | `transfert_hors_ue` |

Trois mentions de l'article 30 sont **attendues** mais non bloquantes, parce que le texte lui-même les tempère : les coordonnées du DPO (« le cas échéant », 30.1.a), les délais d'effacement (« dans la mesure du possible », 30.1.f) et la description des mesures de sécurité (« dans la mesure du possible », 30.1.g) ; de même la précision sur les transferts, due seulement s'il y en a (30.1.e). Le script `validate.py` signale leur absence par un avertissement, et refuse un transfert déclaré sans précision.

Tout le reste (base légale, source, caractère obligatoire du recueil, décision automatisée, données sensibles, AIPD, droits, dates, statut, SIRET) est **facultatif** : ce sont les éléments d'information des personnes (articles 13 et 14) et les enrichissements que la CNIL recommande et renseigne dans son propre registre. Un registre strictement conforme à l'article 30 passe donc la validation ; un registre à la manière de la CNIL l'exploite pleinement.

Les lignes `qualite = sous_traitant` sont soumises aux mêmes champs obligatoires que celles du responsable de traitement, bien que l'article 30.2 ne demande pas les catégories de personnes, de données ni de destinataires : un sous-traitant les connaît par le contrat de l'article 28, et leur absence rendrait le fichier publié peu lisible. Ce choix est ouvert à la discussion.

### Nom du DPO

L'article 30.1.a demande « le nom et les coordonnées » du délégué dans le registre tenu par l'organisme. Le schéma, qui décrit la version publiée, ne demande que des coordonnées (`dpo_contact`) et recommande une adresse fonctionnelle ou un formulaire : l'objectif de la mention (que le délégué soit joignable) est atteint, et le nom d'une personne physique est une donnée personnelle qui n'a pas à figurer dans un fichier en open data. Le champ reste libre : un organisme qui souhaite publier le nom de son délégué, comme le fait la CNIL, peut le faire.

### Périmètre de publication et secrets protégés

L'organisme peut légitimement ne pas publier certaines activités (par exemple relevant de la défense nationale, de la sûreté de l'État, de la recherche d'infractions) ou en donner une description allégée. Dans ce cas il est recommandé :

1. d'indiquer dans la **description du jeu de données** sur data.gouv.fr le périmètre retenu (« registre complet », « activités au service du public uniquement », « hors activités couvertes par l'article L311-5 du CRPA ») ;
2. de conserver une **numérotation stable** (`activite_id`) même lorsque des activités sont omises, pour que les réutilisateurs voient qu'il existe des trous volontaires.

À titre d'exemple, la CNIL publie l'intégralité de son registre, y compris des activités sensibles (protection du secret de la défense nationale, contrôles), en décrivant les catégories de données sans détail opérationnel.

## 3. Conventions de saisie

- **Encodage** UTF-8, séparateur de colonnes `,` ou `;` (l'un ou l'autre est accepté par les validateurs), en-têtes exactement comme dans `schema.json`.
- **Valeurs multiples** dans une même cellule (finalités, catégories de personnes, destinataires, etc.) : séparées par ` | ` (barre verticale entourée d'espaces). Le point-virgule est évité pour ne pas entrer en conflit avec le séparateur CSV usuel en France.
- **Dates** au format `AAAA-MM-JJ`.
- **Booléens** : `true` / `false` (`oui` / `non` acceptés).
- **Codes** (`base_legale`, `droits_personnes`, énumérations) : en minuscules, sans accent, comme listés dans le schéma. Les libellés en clair peuvent être donnés dans les champs `*_precision`.
- **Champ vide** : cellule vide (pas de `NA`, `N/A`, `-`).

## 4. Dictionnaire des champs

Les champs sont dans l'ordre attendu dans le fichier. Statut : **obligatoire** (article 30), attendu (article 30 tempéré par « le cas échéant » ou « dans la mesure du possible », avertissement du script de contrôle) ou facultatif. La colonne « Référence » indique l'article du RGPD ou la pratique dont le champ découle ; « reco. CNIL » signale les enrichissements que la CNIL recommande sans qu'ils soient exigés par l'article 30.

| Champ | Type | Statut | Référence | Description |
|---|---|---|---|---|
| `organisme_siret` | string | facultatif | Pratique schema.data.gouv.fr | Numéro SIRET (14 chiffres) de l'organisme qui publie le registre. |
| `organisme_nom` | string | **obligatoire** | Art. 30.1.a / 30.2.a | Dénomination de l'organisme qui publie le registre. |
| `organisme_contact` | string | **obligatoire** | Art. 30.1.a / 30.2.a | Moyen de contact de l'organisme qui publie le registre (article 30.1.a pour un responsable de traitement, article 30.2.a pour un sous-traitant) : adresse postale, URL d'un formulaire de contact ou adresse électronique fonctionnelle. |
| `qualite` | string (énum.) | **obligatoire** | Art. 30.1 / 30.2 | Qualité dans laquelle l'organisme met en œuvre l'activité : responsable de traitement (article 30.1), responsable conjoint (article 26) ou sous-traitant agissant pour le compte d'un tiers (article 30.2). |
| `responsable_traitement_nom` | string | **obligatoire** | Art. 30.1.a / 30.2.a | Nom du responsable de traitement (article 30.1.a). |
| `responsable_traitement_contact` | string | **obligatoire** | Art. 30.1.a / 30.2.a | Moyen de contact du responsable de traitement désigné dans responsable_traitement_nom (article 30.1.a, 30.2.a) : adresse postale, URL d'un formulaire de contact ou adresse électronique fonctionnelle. |
| `responsable_conjoint_nom` | string | facultatif | Art. 30.1.a, 26 | Le cas échéant, nom et coordonnées du ou des responsables conjoints du traitement (article 30.1.a). |
| `representant_ue` | string | facultatif | Art. 30.1.a / 30.2.a, 27 | Le cas échéant, nom et coordonnées du représentant dans l'Union (article 27) du responsable de traitement ou, pour une ligne de qualite = sous_traitant, du sous-traitant ou du responsable de traitement pour le compte duquel il agit (article 30.1.a et 30.2.a). |
| `dpo_contact` | string | attendu | Art. 30.1.a / 30.2.a (« le cas échéant »), 37 | Moyen de contact du délégué à la protection des données (article 30.1.a et 30.2.a, « le cas échéant ») : adresse électronique fonctionnelle, URL d'un formulaire ou adresse postale. |
| `activite_id` | string | **obligatoire** | Technique (clé primaire) | Identifiant de l'activité de traitement, unique au sein du fichier et stable dans le temps (ne pas renuméroter lors d'une mise à jour). |
| `domaine` | string | facultatif | Pratique CNIL | Regroupement fonctionnel des activités (ex. « Gestion des demandes des usagers », « Ressources humaines »). |
| `activite_nom` | string | **obligatoire** | Art. 30 (désignation), 30.2.b | Intitulé de l'activité de traitement, tel qu'il figure dans le registre. |
| `finalites` | string | **obligatoire** | Art. 30.1.b | Finalités de l'activité de traitement (article 30.1.b). |
| `base_legale` | string | facultatif | Art. 6.1, 13.1.c (reco. CNIL) | Base(s) légale(s) du traitement au sens de l'article 6.1 du RGPD, sous forme de code(s) : consentement (6.1.a), contrat (6.1.b), obligation_legale (6.1.c), interets_vitaux (6.1.d), mission_interet_public (6.1.e), interet_legitime (6.1.f). |
| `base_legale_precision` | string | facultatif | Art. 13.1.c | Référence du ou des textes fondant le traitement (loi, décret, arrêté, règlement européen, délibération) et, le cas échéant, répartition des bases légales par finalité. |
| `personnes_concernees` | string | **obligatoire** | Art. 30.1.c | Catégories de personnes dont les données sont traitées (article 30.1.c). |
| `categories_donnees` | string | **obligatoire** | Art. 30.1.c | Catégories de données à caractère personnel traitées (article 30.1.c) : identité, coordonnées, données de connexion, vie professionnelle, informations d'ordre économique et financier, etc. |
| `donnees_sensibles` | string (énum.) | facultatif | Art. 9, 10 (reco. CNIL) | Indique si l'activité traite des catégories particulières de données (article 9 : santé, opinions, origine, etc.), des données relatives aux condamnations et infractions (article 10), les deux, ou aucune. |
| `source_donnees` | string | facultatif | Art. 14.2.f | Origine des données : personnes concernées elles-mêmes, services internes, autres administrations, API publiques (FranceConnect, API Entreprise, etc.), sources ouvertes, etc. |
| `caractere_obligatoire` | string | facultatif | Art. 13.2.e | Indique si la fourniture des données est obligatoire (réglementaire ou contractuelle) ou facultative, et les conséquences de la non-fourniture (article 13.2.e). |
| `destinataires` | string | **obligatoire** | Art. 30.1.d | Catégories de destinataires auxquels les données ont été ou seront communiquées (article 30.1.d), y compris les sous-traitants et les destinataires situés dans des pays tiers. |
| `sous_traitants` | string | facultatif | Art. 28, 30.2 | Le cas échéant, catégories ou noms des sous-traitants intervenant sur l'activité (hébergeur, éditeur en mode SaaS, prestataire de maintenance, etc.). |
| `transfert_hors_ue` | string (énum.) | **obligatoire** | Art. 30.1.e / 30.2.c | Indique si des transferts de données vers un pays tiers ou une organisation internationale sont réalisés ou prévus (article 30.1.e). |
| `transfert_hors_ue_precision` | string | attendu | Art. 30.1.e / 30.2.c, 44-49 | Attendu dès que transfert_hors_ue vaut oui ou possible (article 30.1.e et 30.2.c) : identification du pays tiers ou de l'organisation internationale, et garanties appropriées (décision d'adéquation, clauses contractuelles types, règles d'entreprise contraignantes, dérogation de l'article 49 ; pour les transferts de l'article 49.1 al. 2, référence des documents attestant des garanties). |
| `decision_automatisee` | boolean | facultatif | Art. 22, 13.2.f | Indique si le traitement comporte une prise de décision entièrement automatisée, y compris un profilage, produisant des effets juridiques ou affectant de manière significative la personne (article 22 ; information prévue à l'article 13.2.f). |
| `decision_automatisee_precision` | string | facultatif | Art. 13.2.f | Si decision_automatisee vaut true : logique sous-jacente, importance et conséquences prévues pour la personne, modalités d'intervention humaine. |
| `duree_conservation` | string | attendu | Art. 30.1.f (« dans la mesure du possible ») | Délais prévus pour l'effacement des différentes catégories de données (article 30.1.f, « dans la mesure du possible »), en texte libre structuré : durée en base active, archivage intermédiaire, événement déclencheur (clôture du dossier, dernier contact, etc.), sort final. |
| `mesures_securite` | string | attendu | Art. 30.1.g / 30.2.d (« dans la mesure du possible »), 32 | Description générale des mesures de sécurité techniques et organisationnelles (article 30.1.g et 30.2.d, « dans la mesure du possible »). |
| `aipd` | string (énum.) | facultatif | Art. 35 (reco. CNIL) | Situation de l'activité au regard de l'analyse d'impact (article 35). |
| `droits_personnes` | string | facultatif | Art. 13.2.b, 15-21 | Droits ouverts aux personnes pour cette activité : acces, rectification, effacement, limitation, opposition, portabilite, directives_post_mortem, retrait_consentement. |
| `droits_exercice_url` | string | facultatif | Art. 12 | Adresse de la page ou du formulaire permettant d'exercer ses droits auprès de l'organisme, ou de la politique de protection des données décrivant cette activité. |
| `fiche_url` | string | facultatif | Pratique | Le cas échéant, adresse d'une fiche détaillée de l'activité (mention d'information, acte réglementaire créant le traitement sur Légifrance, délibération). |
| `date_creation` | date | facultatif | Pratique | Date à laquelle l'activité a été inscrite au registre (AAAA-MM-JJ). |
| `date_maj` | date | facultatif | Pratique CNIL | Date de dernière mise à jour de la fiche (AAAA-MM-JJ). |
| `statut` | string (énum.) | facultatif | Pratique | actif : traitement en cours ; supprime : traitement arrêté, conservé dans le registre à titre historique. |

Clé primaire : (`organisme_nom`, `activite_id`).

### Règles de cohérence non exprimables en Table Schema

Elles sont vérifiées par le script `validate.py` (qui enchaîne le contrôle Table Schema puis ces règles) :

- `transfert_hors_ue_precision` est obligatoire si `transfert_hors_ue` vaut `oui` ou `possible`.
- `decision_automatisee_precision` est obligatoire si `decision_automatisee` vaut `true`.
- `responsable_conjoint_nom` est obligatoire si `qualite` vaut `responsable_conjoint`.
- Si `qualite` vaut `sous_traitant`, `responsable_traitement_nom` désigne le(s) client(s) et non l'organisme lui-même.
- Si `base_legale` contient `consentement` et que `droits_personnes` est renseigné, il doit contenir `retrait_consentement`.
- Une ligne `qualite = sous_traitant` ne désigne qu'un seul responsable de traitement, différent de l'organisme.

## 5. Articulation avec le registre interne et les outils

Le schéma est conçu comme **la vue publique d'un registre interne plus riche**. Un organisme qui tient son registre dans un tableur, Grist ou un logiciel DPO peut :

1. aligner les colonnes de son registre interne sur les noms de champs du schéma ;
2. ajouter une colonne interne `publiable` (oui / non / allégé) ;
3. exporter les lignes `publiable = oui` avec les seules colonnes du schéma.

Un modèle Grist conforme est fourni dans [`modele-grist/`](modele-grist/). Il tient le registre interne (colonnes de gestion, contrôles R1 à R5 et A1 à A3, revue périodique, droits par profil) et contient un tableau dont les 35 colonnes portent les noms des champs du schéma : son téléchargement en CSV donne directement le fichier publiable. Il est livré avec les 20 activités de l'exemple. Sa documentation, avec des captures d'écran prises dans Grist, est dans [`modele-grist/README.md`](modele-grist/README.md).

## 6. Valider un fichier

```bash
pip install frictionless
# contrôle Table Schema seul
frictionless validate mon-registre.csv --schema https://raw.githubusercontent.com/theochass/schema-data-registre-traitement-RGPD/v0.1.0/schema.json
# contrôle Table Schema + règles de cohérence conditionnelles
python3 validate.py mon-registre.csv --schema schema.json
```

Une fois le schéma référencé sur [schema.data.gouv.fr](https://schema.data.gouv.fr/), un fichier peut aussi être contrôlé en ligne avec le validateur [Validata](https://validata.fr/).

Sans frictionless, `validate.py` ne fait que le contrôle des règles et l'indique (« Table Schema : non vérifié »).

Le dépôt contient une intégration continue ([`.github/workflows/validation.yml`](.github/workflows/validation.yml)) : à chaque modification, elle valide le schéma (`frictionless validate --type schema schema.json`), vérifie que `exemple-valide.csv` et `exemple-fictif.csv` passent et que `exemple-invalide.csv` est rejeté.

Erreurs volontaires de `exemple-invalide.csv` : finalités vides (champ obligatoire), qualité hors liste, date de mise à jour au format JJ/MM/AAAA, base légale qui ne respecte pas le motif, transfert déclaré sans précision (règle R1), identifiant en double (clé primaire).

## 7. Gouvernance et contributions

- Les évolutions suivent le [versionnement sémantique](https://semver.org/lang/fr/) : correctif de documentation (patch), ajout de champ facultatif (mineur), changement de nom ou de caractère obligatoire d'un champ (majeur).
- Les propositions se font par *issue* ou *pull request* sur ce dépôt.
- Points ouverts pour la discussion initiale :
  - faut-il une énumération fermée pour `personnes_concernees` et `categories_donnees` (listes proposées par la CNIL dans son modèle de registre) plutôt que du texte libre ? Le texte libre facilite l'adoption, l'énumération facilite la comparaison ;
  - faut-il scinder le fichier en deux ressources (une table « organisme » et une table « activités ») pour éviter la répétition des coordonnées ? Le choix d'une table unique suit la pratique de schema.data.gouv.fr (SIRET et nom répétés sur chaque ligne) ;
  - faut-il un champ `applications` (systèmes d'information support) ? Il est utile en interne mais sensible en publication ;
  - nommage des champs : le guide de data.gouv.fr recommande le camelCase avec un préfixe commun ; le schéma suit le snake_case, comme d'autres schémas nationaux. À trancher avant une version 1.0.0, un renommage étant un changement majeur ;
  - SIRET : le même guide recommande de rendre obligatoires le nom et le SIRET de l'organisme sur chaque ligne ; le schéma laisse `organisme_siret` facultatif, l'article 30 ne l'exigeant pas.

## 8. Licence

Schéma et documentation sous [Licence Ouverte / Open Licence 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
