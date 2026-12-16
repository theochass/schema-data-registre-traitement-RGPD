# Transposer des registres déjà publiés dans le schéma « registre des activités de traitement »

Analyse du 16 décembre 2026, sur la version 0.1.0 du schéma. Trois registres publiés sur data.gouv.fr ont été convertis automatiquement dans le format du schéma, puis contrôlés avec frictionless et `validate.py`.

| Registre | Jeu de données | Mise à jour de la source |
|---|---|---|
| Ville de La Rochelle | [registre des traitements, ville de La Rochelle](https://www.data.gouv.fr/datasets/registre-des-traitements-de-donnees-a-caractere-personnel-ville-de-la-rochelle) | 2026-12-01 |
| Région Île-de-France | [registre des traitements de la Région Île-de-France](https://www.data.gouv.fr/datasets/registre-des-traitements-de-donnees-a-caractere-personnel-de-la-region-ile-de-france-rgpd) | 2026-11-18 |
| Mairie de Toulouse | [registre légal CNIL, mairie de Toulouse](https://www.data.gouv.fr/datasets/registre-legal-cnil-mairie-de-toulouse) | 2025-08-01 |

Les trois jeux sont sous Licence Ouverte 2.0.

## 1. En bref

| | La Rochelle | Île-de-France | Toulouse |
|---|---|---|---|
| Activités | 271 | 178 | 172 |
| Format de la source | CSV de 28 colonnes calqué sur le modèle de registre de la CNIL | CSV de 16 colonnes, dont un tableau HTML par activité | CSV de 10 colonnes en texte libre |
| Lignes valides telles quelles | **198 (73 %)** | 0 | 0 |
| Lignes valides une fois les coordonnées de l'organisme ajoutées | 198 (73 %) | **152 (85 %)** | 0 |
| Obstacle principal | transferts non renseignés (36 lignes) ou sans précision (26) | coordonnées de l'organisme absentes du fichier ; transferts sans précision (16) | aucune information sur les transferts hors UE (champ obligatoire) ; pas d'identifiant |
| Effort de transposition | **faible** : correspondance presque colonne à colonne | **moyen** : tableau HTML à décomposer, « Idem » à résoudre | **élevé** : un champ obligatoire à collecter pour 172 activités, textes à découper |

À retenir :

1. **Le schéma absorbe le contenu des trois registres sans perte de sens majeure.** Chaque information de l'article 30 présente dans une source trouve sa place. Ce qui se perd, c'est surtout de la structure : durées et destinataires par type de données en Île-de-France, distinction des destinataires internes et externes à La Rochelle.
2. **Le blocage le plus fréquent est `transfert_hors_ue`**, le seul champ obligatoire qui manque réellement : 100 % des lignes à Toulouse, 13 % à La Rochelle, 5 % en Île-de-France. Et sur les 42 activités qui déclarent un transfert, **aucune ne précise le pays ni les garanties** (règle R1).
3. **Les mentions attendues manquent plus que les obligatoires** : pas de délégué à la protection des données (DPO) dans deux registres sur trois, pas de mesures de sécurité dans deux sur trois, aucune base légale à La Rochelle.
4. **Un champ rempli n'est pas forcément informatif.** La Rochelle indique la même durée de conservation et les mêmes mesures de sécurité pour ses 271 activités. Le schéma ne peut pas le détecter.
5. **Les nomenclatures de catégories de données divergent** : 53 libellés en Île-de-France, les 11 cases du modèle CNIL à La Rochelle, du texte libre à Toulouse. C'est un argument concret pour la question ouverte d'une liste fermée (README, partie 7).

## 2. Méthode

- `transposer.py` contient un convertisseur par registre. Il ne reprend que ce que contient la source, plus ce que dit la fiche data.gouv.fr du jeu sur l'organisme (nom, adresse). **Une information absente reste vide** : rien n'est inventé, et la validation mesure donc l'écart réel.
- `bilan.py` valide chaque fichier produit avec frictionless (Table Schema), applique les règles R1 à R5 et les avertissements A1 à A3 de `validate.py`, et calcule le taux de remplissage de chaque champ.
- Les fichiers produits sont écrits dans `sorties/` (`idf.csv`, `toulouse.csv`, `larochelle.csv`), avec le bilan chiffré dans `sorties/bilan.json`. Ils ne sont pas versionnés dans ce dépôt : ils reprennent les données publiées par les organismes, dont quelques adresses nominatives.

Pour reproduire, depuis ce dossier, après avoir téléchargé les trois CSV des liens ci-dessus :

```bash
pip install frictionless
python3 transposer.py --schema ../../schema.json \
  --idf idf.csv --toulouse toulouse.csv --larochelle larochelle.csv --sortie sorties
python3 bilan.py --depot ../.. sorties/idf.csv sorties/toulouse.csv sorties/larochelle.csv
```

## 3. Registre par registre

### 3.1 Ville de La Rochelle : facile

Le fichier suit le modèle de registre de la CNIL, avec une colonne oui / non par catégorie de données. C'est le registre le plus proche du schéma.

| Champ du schéma | Source | Transformation |
|---|---|---|
| `organisme_nom`, `responsable_traitement_nom` | `COLLECTIVITE` | directe |
| `organisme_contact`, `responsable_traitement_contact` | `RESPONSABLE_COORDONNEES` | lignes de l'adresse jointes |
| `activite_id` | `TRAITEMENT_ID` | directe (identifiant numérique stable) |
| `activite_nom` | `TRAITEMENT_NOM` | directe |
| `domaine` | `SERVICE_EN_CHARGE` | un service plutôt qu'un domaine, mais c'est le seul regroupement disponible |
| `qualite` | `ROLE` | « Responsable de traitement » ou « Sous-traitance » |
| `finalites` | `FINALITE_PRINCIPALE` + `SOUS_FINALITES` (liste JSON) | jointes par « \| » |
| `personnes_concernees` | `PERSONNE_CONCERNEE` (liste JSON) | jointes par « \| » |
| `categories_donnees` | 11 colonnes oui / non (`DONNEE_IDENTITE`, `VIE_PERSONNELLE`, etc.) | libellés des cases cochées |
| `donnees_sensibles` | `DONNEE_SENSIBLE`, `INFO_CONDAMNATION_INFRACTION` | combinaison vers aucune, article_9, article_10, articles_9_et_10 |
| `destinataires` | `DESTINATAIRE_INTERNE`, `_EXTERNE`, `_TIERS_AUTORISE` | fusionnés |
| `transfert_hors_ue` | `TRANSFERT_HORS_UE` | Oui / Non vers oui / aucun |
| `duree_conservation`, `mesures_securite` | colonnes du même nom | directe |
| `date_maj` | `DATE_REVISION` | heure supprimée |

**Ce qui manque**

- La **base légale**, sur toutes les lignes. Le champ est facultatif dans le schéma, mais c'est une information due aux personnes (article 13).
- Le **contact du DPO**, sur toutes les lignes (271 avertissements A3).
- Les **transferts** : non renseignés sur 36 lignes (champ obligatoire), et déclarés sans précision sur 26 (règle R1). Les transferts déclarés concernent notamment des sites web, une application mobile et une billetterie.
- Les **finalités**, absentes sur 10 lignes (sur 15 autres, seules les sous-finalités existent et ont été reprises), et les **destinataires**, absents sur 11 lignes.
- Les coordonnées du client pour les 2 lignes de sous-traitance.

**Ce qui ne rentre pas, ou se perd**

- La distinction entre destinataires internes, externes et tiers autorisés est perdue à la fusion. Les « destinataires externes » mélangent des partenaires (CCAS, Éducation nationale) et des éditeurs de logiciels, donc des sous-traitants. Ils ne peuvent pas être répartis automatiquement entre `destinataires` et `sous_traitants`.
- Les cases « NIR », « données hautement personnelles » et « cookies » n'ont pas d'équivalent codé dans le schéma. Elles deviennent du texte dans `categories_donnees`.

**Anomalies de la source**

- Les 2 lignes de sous-traitance mettent le client (INSEE) dans la colonne « responsable conjoint ». Le schéma les traite correctement en `sous_traitant`, avec l'INSEE comme responsable de traitement. L'une des deux (fiches de présence des centres de loisirs) semble rattachée à l'INSEE par erreur, à vérifier.
- La durée de conservation et les mesures de sécurité sont un même texte générique pour les 271 activités. Les champs sont remplis et le contrôle passe, mais l'information attendue par l'article 30.1.f manque en pratique.

### 3.2 Région Île-de-France : moyen

Le fichier sort d'un logiciel de gestion de registre. Il est riche : pour chaque famille de personnes, un tableau HTML donne, par type de données, les destinataires et la durée de conservation, avec un niveau de sensibilité de 1 à 4.

| Champ du schéma | Source | Transformation |
|---|---|---|
| `organisme_nom` | organisme du jeu de données | constante « Région Île-de-France » |
| `activite_id` | `numero` | directe (identifiant stable) |
| `activite_nom` | `title` | directe |
| `domaine` | `metier` | directe (18 valeurs) |
| `finalites` | `finalite` + `sous_finalites_html` | éléments de liste HTML extraits, phrases d'introduction retirées |
| `base_legale`, `base_legale_precision` | `base_juridique` (5 libellés « 6 a » à « 6 f »), `precisions_base_juridique` | correspondance exacte vers les codes |
| `qualite`, `responsable_conjoint_nom` | `responsables_conjoints_txt` | responsable_conjoint si renseigné (12 lignes) |
| `personnes_concernees` | `personnes_concernees` | séparateur « , » remplacé par « \| » |
| `categories_donnees`, `destinataires`, `duree_conservation` | `tableau_de_donnees` (HTML) | tableau décomposé ; les 2 443 « Idem » remplacés par la valeur de la ligne précédente ; durées regroupées par valeur (« Identité de base, Coordonnées : 1 an ») |
| `donnees_sensibles` | types de données du tableau | « Données de santé », « Médecine du travail », « Accidents du travail », « Situation d'invalidité ou handicap », « Activités syndicales » vers article 9 ; « Condamnations pénales ou infractions », « Casier judiciaire » vers article 10 |
| `transfert_hors_ue` | `flux_transfrontaliers` | Oui / Non vers oui / aucun ; « Non renseigné » laissé vide |
| `statut` | `status` | « Publié » vers actif |

**Ce qui manque**

- Les **coordonnées de la Région** (organisme et responsable de traitement), absentes du fichier comme de la fiche data.gouv.fr. Ce sont des constantes à saisir une fois : avec elles, **152 lignes sur 178 deviennent valides**.
- Le **contact du DPO** (178 avertissements A3) et les **mesures de sécurité** (178 avertissements A2).
- La **précision des transferts**, pour les 16 activités qui en déclarent (règle R1) ; 9 lignes sont marquées « Non renseigné ».
- Les **personnes concernées** sur 2 lignes, et aucune **date** (un numéro de version existe, mais pas de date).

**Ce qui ne rentre pas, ou se perd**

- **La structure par type de données.** Le registre donne, pour chaque type de données d'une activité, ses propres destinataires et sa propre durée de conservation. Le schéma n'a qu'une cellule par activité : la convention « Type : durée \| Type : durée » garde l'information, mais en texte (255 caractères en moyenne), et le lien entre un type de données et ses destinataires est perdu.
- Le **niveau de sensibilité** (1 à 4) et les **notes détaillées** par type de données.
- Les **sous-traitants**, que la source donne seulement par oui / non (165 oui). Le champ `sous_traitants` attend des noms ou des catégories : il est laissé vide.
- Le **numéro de version** de chaque fiche.

**Anomalies de la source**

- Le champ « responsables conjoints » contient deux fois « N/A » et une fois le texte d'un modèle non rempli (« Nom Adresse CP, Ville Pays Téléphone Mail »).
- Le tableau HTML est placé dans une cellule de CSV, ce qui rend le fichier difficile à réutiliser sans programme.

### 3.3 Mairie de Toulouse : difficile

Le fichier (« registre légal CNIL ») est court et en texte libre. Il ne contient ni identifiant, ni nom d'activité distinct de la finalité, ni information sur les transferts.

| Champ du schéma | Source | Transformation |
|---|---|---|
| `organisme_nom`, `organisme_contact` | fiche data.gouv.fr (« Mairie de Toulouse, 1 Place du Capitole ») | constantes |
| `qualite` | fiche data.gouv.fr (« mis en œuvre par la Mairie ») | responsable_traitement par déduction |
| `dpo_contact` | adresse du DPO mutualisé, présente dans la colonne des contacts | constante déduite |
| `activite_id` | aucune | **numéro d'ordre TLS-001 à TLS-172, non stable** |
| `activite_nom`, `finalites` | `Finalité(s)` | même texte dans les deux champs (104 caractères en moyenne) |
| `domaine` | `Service en charge de la mise en œuvre` | 107 services différents |
| `base_legale`, `base_legale_precision` | `Base légale` (69 rédactions différentes) | codes extraits par mots-clés (149 lignes sur 172, dont 25 à plusieurs bases) ; texte d'origine gardé en précision quand il dit plus que le code |
| `personnes_concernees`, `categories_donnees` | colonnes du même nom | séparateurs « / » et « , » remplacés par « \| » |
| `destinataires`, `duree_conservation` | colonnes du même nom | directe |
| `droits_exercice_url` | `Contact pour exercice des droits` (courriels) | transformé en lien `mailto:` (154 lignes) |
| `fiche_url` | `Lien vers le téléservice` | directe (34 lignes) |
| `date_maj` | `Mise à jour` (« 08-2022 ») | **date approchée au 1er du mois** |

**Ce qui manque**

- Le **transfert hors UE**, sur les 172 lignes : c'est un champ obligatoire, donc aucune ligne n'est valide. Si la Mairie le renseignait, **167 lignes sur 172 deviendraient valides**.
- Un **identifiant stable** : le numéro d'ordre utilisé changera à la prochaine mise à jour du fichier.
- Les **mesures de sécurité** (172 avertissements A2).
- Une **base légale exploitable** pour 23 lignes : 5 sont vides, 17 ne citent qu'une ancienne formalité CNIL, 1 ne cite qu'un article du Code de l'urbanisme.

**Ce qui ne rentre pas, ou se perd**

- **Les formalités antérieures au RGPD** : 31 lignes citent une déclaration normale, une norme simplifiée, une autorisation unique (AU-001, AU-016, etc.) ou une dispense. Ces régimes ont disparu le 25 mai 2018 et n'ont pas d'équivalent dans le schéma. Le texte est gardé dans `base_legale_precision`.
- **La date au mois près** : le schéma demande un jour. Il faut soit inventer le jour (choix fait ici, 1er du mois), soit perdre l'information.
- **Le contact par activité pour exercer ses droits** est un courriel, alors que le schéma ne prévoit qu'une adresse web. Le lien `mailto:` est un contournement valide mais peu naturel.
- **Plusieurs liens dans une cellule** : 5 lignes donnent deux adresses ou du texte autour du lien, ce que le format `uri` de `fiche_url` refuse.

**Anomalies de la source**

- Environ 15 contacts semblent être des adresses nominatives (format prénom.nom), donc des données personnelles d'agents dans un fichier ouvert. Le schéma recommande des adresses fonctionnelles.
- Les catégories de personnes sont saisies sans normalisation (« Usagers », « USAGERS », etc.) : 129 libellés différents.

## 4. Ce que cela apprend sur le schéma

Ce sont des pistes de discussion : le schéma n'a pas été modifié.

| Constat | Piste |
|---|---|
| `transfert_hors_ue` est le seul champ obligatoire qui bloque réellement, dans les trois registres. | Le garder obligatoire : c'est une mention de l'article 30.1.e. Ajouter au README une phrase sur ce point, qui est souvent oublié. |
| Aucune des 42 activités déclarant un transfert ne précise le pays ni les garanties. | Garder la règle R1 (l'article 30.1.e demande d'identifier le pays tiers) et l'expliquer dans le README. |
| Toulouse date ses fiches au mois près. | Accepter `AAAA-MM` pour `date_maj`. Cela changerait le type du champ (date vers texte avec motif), donc le fond du schéma, à décider. |
| Plusieurs liens par cellule, contacts par courriel. | Accepter plusieurs adresses séparées par « \| » dans `fiche_url` et `droits_exercice_url`, et dire dans le README que `mailto:` est accepté. |
| Trois nomenclatures différentes de catégories de données. | Nourrit la question ouverte d'une liste fermée. La liste du modèle CNIL (celle de La Rochelle) est la plus simple à adopter ; celle de l'Île-de-France est plus fine. |
| NIR, données hautement personnelles, cookies : signalés par deux registres, sans champ codé dans le schéma. | Ajouter un champ facultatif pour le NIR, dont l'usage est encadré par chaque État (article 87 du RGPD). Changement mineur, compatible. |
| Les « destinataires externes » mélangent partenaires et éditeurs de logiciels. | Rappeler dans la description de `destinataires` et de `sous_traitants` la différence entre les deux. |
| La source fournit le service en charge, pas un domaine. | Accepter un service dans `domaine`, ou ajouter un champ facultatif `service`. |
| Un registre sans identifiant ne peut pas être suivi d'une version à l'autre. | Confirme l'intérêt d'`activite_id` obligatoire et stable ; le README peut conseiller une numérotation à créer une fois pour toutes. |
| Des champs remplis à l'identique sur toutes les lignes (La Rochelle). | Ajouter à `validate.py` un avertissement quand `duree_conservation` est le même texte sur toutes les lignes. |
| Des adresses nominatives dans un registre ouvert (Toulouse). | Ajouter à `validate.py` un avertissement sur les courriels au format prénom.nom. |

## 5. Défaut relevé dans `validate.py`, corrigé

En lisant ces fichiers, `validate.py` se trompait sur certaines lignes. Il demandait à Python (`csv.Sniffer`) de deviner le format du fichier à partir des 4 premiers kilo-octets. Si ce début ne contient pas de guillemet doublé (`""`), le module en déduit que les guillemets ne sont pas doublés, et toute cellule qui en contient plus loin est mal découpée.

- **Effet mesuré :** 19 lignes lues de travers en Île-de-France, 4 à Toulouse, 15 à La Rochelle. Cela fausse des avertissements : 6 en trop à La Rochelle (A1 et A2) ; en Île-de-France, 6 A1 en trop et 6 A2 manqués.
- **Exemples du dépôt :** aucun effet.
- **Frictionless :** il lit correctement, donc le contrôle Table Schema n'est pas touché.
- **Correction :** ne demander au module que le séparateur, et garder les règles CSV standard pour les guillemets. Elle est appliquée dans cette version de `validate.py` ; les chiffres de ce document sont ceux d'une lecture correcte.

```python
# validate.py, fonction charger
try:
    separateur = csv.Sniffer().sniff(extrait, delimiters=",;").delimiter
except csv.Error:
    separateur = ","
return list(csv.DictReader(f, delimiter=separateur))
```

## 6. Fichiers

- `transposer.py` : les trois convertisseurs.
- `bilan.py` : validation et taux de remplissage.
- `sorties/` (produit par les scripts, non versionné) : les trois registres transposés, qui reprennent les données publiées par chaque organisme avec leurs défauts, et `bilan.json`, qui donne les erreurs par champ et le taux de remplissage de chaque registre.
