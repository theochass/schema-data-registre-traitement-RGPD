# Le registre complet de la CNIL dans le format du schéma

[`registre-cnil-complet.csv`](registre-cnil-complet.csv) contient les **57 activités de traitement** du registre publié par la CNIL (PDF de 133 pages, version du 20 mai 2026), mises au format du schéma. Le fichier passe tous les contrôles : frictionless et `validate.py` ne trouvent aucune erreur ni aucun avertissement.

Source : https://www.cnil.fr/fr/la-cnil-publie-son-registre-rgpd

## Comment il a été fait

- **20 activités** sont les lignes de [`exemple-valide.csv`](../../exemple-valide.csv), reprises à l'identique. Elles avaient été saisies et relues à la main.
- **37 activités** ont été extraites automatiquement du PDF par [`extraire.py`](extraire.py).
  - Le PDF est converti en texte en gardant sa mise en page en deux colonnes. Chaque fiche est découpée selon les rubriques du modèle CNIL : finalités, base juridique, personnes, données, destinataires, transferts, durées, droits, etc.
  - Chaque rubrique est ensuite convertie vers un ou plusieurs champs du schéma.
  - Les textes sont repris tels quels. Seuls les champs codés sont déduits.

| Champ du schéma | Comment il est rempli |
|---|---|
| `activite_id`, `activite_nom`, `domaine` | numéro de la fiche ; titre et domaine de la table des matières |
| `finalites`, `personnes_concernees`, `categories_donnees`, `source_donnees`, `destinataires` | éléments de liste de la fiche, joints par « \| ». Une liste précédée d'un intertitre (« Pour les citoyens : ») devient un seul élément « Pour les citoyens : a, b, c » |
| `base_legale` | codes déduits des mentions « article 6 (1) a » à « f » ; le texte complet va dans `base_legale_precision` |
| `donnees_sensibles` | article 9 si les données citent la santé, le handicap, les opinions, la biométrie, etc. ; article 10 si elles citent des infractions, condamnations ou le casier judiciaire |
| `transfert_hors_ue` | aucun, possible ou oui selon la rédaction de la rubrique ; le texte va dans la précision |
| `decision_automatisee` | false si la fiche écarte toute décision automatisée sans exception, true sinon |
| `droits_personnes` | droits cités dans la rubrique « Droits des personnes concernées » |
| `sous_traitants` | destinataires qui sont des prestataires, des hébergeurs ou des éditeurs |
| `date_maj` | date de dernière mise à jour de la fiche |
| Coordonnées, DPO, liens, SIRET | mêmes valeurs que dans `exemple-valide.csv` : adresse et formulaires de la CNIL, sans nom de personne |

## Fiabilité de l'extraction automatique

L'extraction a été lancée aussi sur les 20 activités saisies à la main, et les deux versions ont été comparées.

| Champs | Accord avec la saisie manuelle |
|---|---|
| Codes : `base_legale`, `donnees_sensibles`, `transfert_hors_ue`, `decision_automatisee`, `droits_personnes`, `date_maj` | **20 sur 20** pour chacun |
| `activite_nom` | 18 sur 20. Pour les 2 autres, la saisie manuelle a pris le titre de la fiche (« Gestion de la lettre d'information (newsletter) ») plutôt que celui de la table des matières |
| Textes : finalités, personnes, données, sources, destinataires, caractère obligatoire, mesures de sécurité | 95 à 100 % des mots de la saisie manuelle retrouvés |
| Textes : base légale, durées, transferts | 83 à 90 % : la saisie manuelle les avait reformulés (« dix ans » devenu « 10 ans », par exemple), l'extraction garde le texte de la CNIL |

## Limites

- **Durées de conservation.** Pour les 37 activités extraites, elles sont reprises telles qu'écrites par la CNIL, souvent en phrases. Les lignes saisies à la main les présentent par catégorie (« Demandes et réponses : 2 ans »). Le fichier mélange donc les deux styles.
- **Données sensibles déduites des mots du texte.** Trois fiches classées « aucune » sont à vérifier, car elles laissent penser à des données sensibles sans les nommer :
  - 6.11 (service d'écoute et de soutien psychologique) ;
  - 7.6 (prévention, santé, sécurité au travail) ;
  - 7.5 (signalements internes, qui peuvent porter sur des faits pénalement répréhensibles).
- **Champs vides faute d'information dans le registre** :
  - `aipd`, `date_creation`, `representant_ue` et `responsable_conjoint_nom` partout ;
  - `droits_personnes` pour l'activité 4.5 (comptes de réseaux sociaux), qui renvoie aux plateformes.
- **Lecture du PDF.** Il est lu par sa mise en page. Une nouvelle version du registre avec une présentation différente demanderait d'ajuster `extraire.py`.

## Refaire le fichier

Il faut `pdftotext` (paquet poppler : `brew install poppler` ou `apt install poppler-utils`). Depuis ce dossier, avec le PDF de la CNIL :

```bash
python3 extraire.py registre_rgpd_de_la_cnil.pdf --schema ../../schema.json \
  --reference ../../exemple-valide.csv --sortie registre-cnil-complet.csv --brut extraction-brute.csv
python3 comparer.py extraction-brute.csv ../../exemple-valide.csv
```

`--brut` écrit aussi l'extraction automatique des 57 activités, sans reprise des lignes saisies à la main. `comparer.py` la compare à `exemple-valide.csv`.
