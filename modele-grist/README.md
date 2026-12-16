# Modèle Grist du registre des activités de traitement

[`registre-traitements.grist`](registre-traitements.grist) est un document [Grist](https://www.getgrist.com/) prêt à l'emploi. Il sert à tenir le registre interne des activités de traitement et à produire, sans ressaisie, le fichier publiable conforme au schéma ([`schema.json`](../schema.json)).

Il est livré avec les 20 activités de [`exemple-valide.csv`](../exemple-valide.csv), reprises du registre publié par la CNIL.

![Page d'accueil : tableau de bord du registre](captures/accueil-tableau-de-bord.png)

## Prendre en main

1. Dans Grist, depuis la page d'accueil : « Ajouter », puis « Importer un document », et choisir `registre-traitements.grist`.
2. Page « 🏛️ Organisme et paramètres » : remplacer les informations de la CNIL par celles de l'organisme. On y trouve le nom, le SIRET, les coordonnées, le contact du DPO, les valeurs par défaut (adresse d'exercice des droits, adresse de la fiche détaillée, mesures de sécurité), le délai de revue en mois et le périmètre publié.
3. Page « 🗂️ Par domaine » : adapter les domaines, puis remplacer les 20 activités d'exemple par celles de l'organisme.

La page « 📖 Mode d'emploi » du document détaille chaque étape.

## Les pages

| Page | Contenu |
|---|---|
| 🏠 Accueil | Tableau de bord : nombre d'activités, activités dans le fichier publiable, fiches à valider, erreurs, mentions manquantes, revues à faire ; répartition par domaine, base légale, données sensibles, transferts et AIPD ; activités à traiter en priorité |
| 📖 Mode d'emploi | Cinq chapitres : prendre en main, remplir une fiche, publier en open data, les contrôles, administrer le document |
| 📚 Dictionnaire du schéma | Les 35 champs du schéma et la colonne du document qui alimente chacun |
| 📋 Registre des activités | Liste des activités ; un clic sur une ligne affiche sa fiche lisible |
| ✏️ Saisir 1 | L'activité, ses finalités et sa base légale, les personnes et les données |
| ✏️ Saisir 2 | Destinataires et transferts, conservation, sécurité et AIPD, droits, liens et dates, validation et publication |
| 🔎 Explorer le registre | Toutes les activités, à filtrer par colonne |
| 🚦 À corriger et à revoir | Les activités qui demandent une action, les plus urgentes en premier |
| 🗂️ Par domaine | Les domaines et leurs activités |
| 📤 Export open data | Marche à suivre pour publier, tableau « Fichier open data » à télécharger, activités écartées du fichier avec la raison |
| 🏛️ Organisme et paramètres | Organisme, contacts, valeurs par défaut, délai de revue, périmètre publié |
| 🤝 Responsables conjoints et clients | Organismes cités comme responsables conjoints, ou comme clients quand l'organisme agit en sous-traitant |

![Registre des activités : liste des activités et fiche de l'activité 1.1](captures/registre-et-fiche.png)

## Saisir une activité

- **Saisie en clair.** Les champs se remplissent avec des listes de choix (« Mission d'intérêt public (6.1.e) », « Possible (au cas par cas) »), des cases à cocher et des dates. Les champs à plusieurs valeurs (finalités, personnes, données, destinataires, etc.) se remplissent à raison d'un élément par ligne.
- **Valeurs données à une nouvelle activité :**
  - un identifiant, dès qu'on choisit son domaine : numéro du domaine, point, numéro suivant (par exemple `1.13`) ;
  - la qualité « Responsable de traitement » et le statut « Actif » ;
  - l'état « ✏️ En rédaction » et la publication « 🌐 Publiée ».
- **Date de dernière mise à jour.** Elle change toute seule quand on modifie le contenu de la fiche.
- **Valeurs par défaut.** Une fiche qui ne précise ni ses mesures de sécurité ni son adresse d'exercice des droits reprend celles de la page « 🏛️ Organisme et paramètres ».
- **Colonnes internes.** Le service pilote, le référent, les applications support et les notes ne sont jamais exportés.

## Les contrôles

Les contrôles reprennent ceux de [`validate.py`](../validate.py) :

| Niveau | Ce qui est contrôlé | Effet |
|---|---|---|
| ❌ Erreur bloquante | Mentions obligatoires de l'article 30 (organisme, identifiant unique, désignation, qualité, finalités, personnes, catégories de données, destinataires, transferts), valeurs reconnues, règles R1 à R5 | L'activité est écartée du fichier publiable |
| ⚠️ Mention attendue manquante | Durées de conservation (A1), mesures de sécurité (A2), contact du DPO (A3) | L'activité reste dans le fichier |
| 🔁 À revoir | Dernière mise à jour plus ancienne que le délai de revue (12 mois par défaut) | Simple rappel, sans effet sur le fichier |

Chaque fiche affiche ce qu'il reste à faire, et la page « 🚦 À corriger et à revoir » trie les activités par urgence :

1. les erreurs ;
2. les mentions attendues manquantes ;
3. les fiches à valider ;
4. les revues, et les fiches non publiées ou allégées sans motif.

Le délai de revue est compté à partir de la date du jour : le nombre de fiches à revoir augmente avec le temps, même sans modification du document.

## Publier en open data

**Ce qui entre dans le fichier.** Une activité entre dans le fichier publiable quand :
- sa fiche est « ✅ Validée » ;
- elle n'est pas « 🚫 Non publiée » ;
- elle n'a aucune erreur bloquante.

Les autres sont listées sous le tableau, avec la raison.

**Le format.** Les 35 colonnes du tableau « Fichier open data » portent les noms des champs du schéma, dans l'ordre. Elles mettent la saisie au format attendu :
- les libellés deviennent des codes (« Mission d'intérêt public (6.1.e) » devient `mission_interet_public`) ;
- un élément par ligne devient une liste de valeurs séparées par ` | ` ;
- les dates s'écrivent `AAAA-MM-JJ` ;
- les cases à cocher deviennent `true` ou `false` ;
- les informations de l'organisme sont reprises sur chaque ligne.

**Pour publier :**
1. Page « 📤 Export open data » : menu ⋮ du tableau « Fichier open data », puis « Télécharger en CSV ».
2. Contrôler le fichier : `python3 validate.py fichier.csv --schema schema.json`.
3. Le publier sur data.gouv.fr, en rattachant la ressource au schéma.

**Deux cas particuliers :**
- **« ✂️ Publiée allégée ».** L'activité figure dans le fichier comme une activité publiée : c'est le texte saisi qu'il faut alléger. Le motif est à indiquer dans la fiche, sinon elle reste dans « 🚦 À corriger et à revoir ».
- **Activité arrêtée.** Ne supprimez pas sa ligne : passez-la au statut « Supprimé ». Elle reste dans le fichier avec `statut = supprime`, et son numéro n'est pas réattribué.

![Export open data : marche à suivre et fichier à télécharger](captures/export-open-data.png)

## Droits d'accès

- Les propriétaires du document peuvent tout modifier, y compris la structure (colonnes, formules).
- Les éditeurs saisissent les activités et les responsables conjoints et clients. Les paramètres, le dictionnaire, le mode d'emploi et la structure sont pour eux en lecture seule.

## Affichage

Quatre panneaux utilisent le widget personnalisé de Grist Labs `@gristlabs/widget-renderhtml` : le tableau de bord, le mode d'emploi, la fiche lisible et la marche à suivre pour publier.

Sur une instance de Grist qui n'a pas accès à ce widget, ces quatre panneaux restent vides. La saisie, les contrôles et le tableau à télécharger n'en dépendent pas.

## Vérification

**Ce qui a été vérifié.** Le 16 décembre 2026, le modèle a été importé dans Grist. Les captures ci-dessus ont été comparées à `exemple-valide.csv` :
- **activités :** 20 au registre et 20 dans le fichier publiable, aucune écartée ;
- **contrôles :** aucune erreur bloquante, aucune mention attendue manquante ;
- **tableau de bord :** les chiffres (domaines, bases légales, données sensibles, transferts, sous-traitants, décision automatisée) sont ceux du fichier d'exemple ;
- **revue :** 15 activités à revoir, celles mises à jour le 21 novembre 2025 ;
- **fiche :** celle de l'activité 1.1 reprend la ligne correspondante ;
- **export :** les colonnes du tableau « Fichier open data » suivent l'ordre du schéma.

**Fichier téléchargé.** Le CSV téléchargé depuis la page « 📤 Export open data » est identique à `exemple-valide.csv` : même en-tête de 35 colonnes, 20 lignes dans le même ordre, 700 cellules sur 700. Il passe `frictionless` et `validate.py` sans erreur ni avertissement. Il est en UTF-8, sans BOM, séparé par des virgules.

## À corriger dans une prochaine version du modèle

- **Paramètre « Périmètre ».** Il indique « 20 des 56 activités », alors que le registre de la CNIL en compte 57. On peut le corriger dans son document, page « 🏛️ Organisme et paramètres ».
- **Marche à suivre pour publier.** Elle écrit « licence Licence Ouverte 2.0 ».
