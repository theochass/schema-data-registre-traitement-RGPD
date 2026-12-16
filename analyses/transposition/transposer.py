#!/usr/bin/env python3
"""Transpose trois registres publiés sur data.gouv.fr dans le schéma registre-traitements.

Principe : on ne reprend que ce que contient la source (et la fiche data.gouv.fr du jeu de
données pour les constantes de l'organisme). Une information absente reste vide : la
validation mesure alors l'écart réel entre la source et le schéma.

Usage :
    python3 transposer.py --schema ../../schema.json \
        --idf idf.csv --toulouse toulouse.csv --larochelle larochelle.csv --sortie sorties/

Sources (téléchargées le 2026-12-16) :
- Région Île-de-France : https://www.data.gouv.fr/datasets/registre-des-traitements-de-donnees-a-caractere-personnel-de-la-region-ile-de-france-rgpd
- Mairie de Toulouse : https://www.data.gouv.fr/datasets/registre-legal-cnil-mairie-de-toulouse
- Ville de La Rochelle : https://www.data.gouv.fr/datasets/registre-des-traitements-de-donnees-a-caractere-personnel-ville-de-la-rochelle
"""
import argparse
import csv
import html
import json
import re
from pathlib import Path

csv.field_size_limit(10**8)


def propre(v):
    """Texte sur une ligne, espaces normalisés."""
    v = html.unescape(v or "").replace(" ", " ")
    return re.sub(r"\s+", " ", v).strip()


def liste(valeurs):
    """Joint des valeurs avec « | », sans doublon ni vide, ordre conservé."""
    vus, out = set(), []
    for v in valeurs:
        v = propre(v).strip(" ,;")
        if v and v.lower() not in vus:
            vus.add(v.lower())
            out.append(v)
    return " | ".join(out)


def lire(chemin, sep):
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


def vide(champs):
    return {c: "" for c in champs}


# --------------------------------------------------------------------------- Île-de-France
BASES_IDF = {
    "(6 a)": "consentement", "(6 b)": "contrat", "(6 c)": "obligation_legale",
    "(6 d)": "interets_vitaux", "(6 e)": "mission_interet_public", "(6 f)": "interet_legitime",
}
ART9_IDF = {"Données de santé", "Données de santé complètes", "Médecine du travail", "Accidents du travail",
            "Situation d'invalidité ou handicap", "Activités syndicales"}
ART10_IDF = {"Données relatives à des condamnations pénales ou infractions", "Casier judiciaire"}


def sensibles(art9, art10):
    return {(False, False): "aucune", (True, False): "article_9",
            (False, True): "article_10", (True, True): "articles_9_et_10"}[(art9, art10)]


def items_html(h):
    return [propre(re.sub(r"<[^>]+>", " ", x)) for x in re.findall(r"<li>(.*?)</li>", h or "", re.S)]


def tableau_idf(h):
    """Lit le tableau HTML « types de données / destinataires / durées » ; résout les « Idem »."""
    types, dest, durees = [], [], []
    for corps in re.findall(r"<tbody>(.*?)</tbody>", h or "", re.S):
        prec_dest = prec_duree = ""
        for tr in re.findall(r"<tr>(.*?)</tr>", corps, re.S):
            tds = [propre(re.sub(r"<[^>]+>", " ", td)) for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            if len(tds) < 3:
                continue
            t, d, du = tds[0], tds[1], tds[2]
            d = prec_dest if d.lower().startswith("idem") else d
            du = prec_duree if du.lower().startswith("idem") else du
            prec_dest, prec_duree = d, du
            types.append(t)
            dest.append(d)
            durees.append((t, du))
    # Durées regroupées par valeur : « Type A, Type B : durée »
    groupes = {}
    for t, du in durees:
        if du:
            groupes.setdefault(du, []).append(t)
    duree = " | ".join(f"{', '.join(dict.fromkeys(ts))} : {du}" for du, ts in groupes.items())
    return types, dest, duree


def idf(rows, champs):
    out = []
    for r in rows:
        l = vide(champs)
        types, dest, duree = tableau_idf(r["tableau_de_donnees"])
        conj = propre(r["responsables_conjoints_txt"])
        conj = "" if conj.upper() in ("N/A", "NA", "") else conj
        sous = [x for x in items_html(r["sous_finalites_html"])
                if x and not x.lower().startswith("les sous-finalités")]
        base = r["base_juridique"]
        l.update(
            organisme_nom="Région Île-de-France",
            organisme_contact="",  # absent de la source
            qualite="responsable_conjoint" if conj else "responsable_traitement",
            responsable_traitement_nom="Région Île-de-France",
            responsable_traitement_contact="",  # absent de la source
            responsable_conjoint_nom=conj,
            activite_id=propre(r["numero"]),
            domaine=propre(r["metier"]),
            activite_nom=propre(r["title"]),
            finalites=liste([r["finalite"]] + sous),
            base_legale=next((c for k, c in BASES_IDF.items() if k in base.replace("(6", " (6").replace("  ", " ")), ""),
            base_legale_precision=propre(r["precisions_base_juridique"]),
            personnes_concernees=liste(r["personnes_concernees"].split(",")),
            categories_donnees=liste(types),
            donnees_sensibles=sensibles(bool(ART9_IDF & set(types)), bool(ART10_IDF & set(types))),
            destinataires=liste(dest),
            transfert_hors_ue={"Oui": "oui", "Non": "aucun"}.get(r["flux_transfrontaliers"].strip(), ""),
            duree_conservation=duree,
            statut="actif" if r["status"].strip() == "Publié" else "",
        )
        out.append(l)
    return out


# --------------------------------------------------------------------------- Toulouse
MOTS_BASES = [
    (r"consentement", "consentement"),
    (r"\bcontrat\b", "contrat"),
    (r"obligation l[ée]gale", "obligation_legale"),
    (r"int[ée]r[êe]t vital", "interets_vitaux"),
    (r"mission d.\s*int[ée]r[êe]t public|autorit[ée] publique|pouvoirs de police|int[ée]r[êe]t g[ée]n[ée]ral", "mission_interet_public"),
    (r"int[ée]r[êe]t l[ée]gitime", "interet_legitime"),
]
FORMALITES = re.compile(r"d[ée]claration normale|engagement de conformit|instruction de conformit|dispense|norme simplifi|\bAU-\d|\bRU-\d|NS-0", re.I)


def bases_toulouse(v):
    txt = propre(v)
    codes = [c for motif, c in MOTS_BASES if re.search(motif, txt, re.I)]
    codes = list(dict.fromkeys(codes))
    simple = txt.lower().replace("’", "'") in {
        "consentement", "contrat", "obligation légale", "intérêt légitime", "mission d'intérêt public",
        "exécution d'une mission d'intérêt public", "exercice de l'autorité publique", "intérêt vital de personnes physiques"}
    return " | ".join(codes), ("" if simple else txt), bool(FORMALITES.search(txt)), not codes and bool(txt)


def date_mois(v):
    m = re.match(r"^\s*(\d{1,2})[-/](\d{4})\s*$", v or "")
    return f"{m.group(2)}-{int(m.group(1)):02d}-01" if m else ""


def toulouse(rows, champs):
    out, cle = [], [k for k in rows[0] if k.startswith("Destinataires")][0]
    stats = {"formalites_anterieures": 0, "base_non_reconnue": 0}
    for i, r in enumerate(rows, start=1):
        l = vide(champs)
        codes, precision, formalite, non_reconnue = bases_toulouse(r["Base légale"])
        stats["formalites_anterieures"] += formalite
        stats["base_non_reconnue"] += non_reconnue
        contact = propre(r["Contact pour exercice des droits des personnes"])
        fin = propre(r["Finalité(s)"])
        l.update(
            organisme_nom="Mairie de Toulouse",
            organisme_contact="1 Place du Capitole 31040 Toulouse Cedex 6",  # fiche data.gouv.fr du jeu
            qualite="responsable_traitement",  # fiche data.gouv.fr : « mis en œuvre par la Mairie »
            responsable_traitement_nom="Mairie de Toulouse",
            responsable_traitement_contact="1 Place du Capitole 31040 Toulouse Cedex 6",
            dpo_contact="DPO-TM-VILLE@toulouse-metropole.fr",  # adresse du DPO présente dans la source
            activite_id=f"TLS-{i:03d}",  # pas d'identifiant dans la source : numéro d'ordre, non stable
            domaine=propre(r["Service en charge de la mise en œuvre"]),
            activite_nom=fin,
            finalites=fin,
            base_legale=codes,
            base_legale_precision=precision,
            personnes_concernees=liste(re.split(r"\s*/\s*|\s*,\s*", r["Catégories de personnes concernées"])),
            categories_donnees=liste(re.split(r"\s*/\s*", r["Catégories de données traitées"])),
            destinataires=propre(r[cle]),
            duree_conservation=propre(r["Durée de conservation"]),
            droits_exercice_url=("mailto:" + contact) if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]+", contact, re.I) else (contact if contact.startswith("http") else ""),
            fiche_url=propre(r["Lien vers le téléservice, le cas échéant"]),
            date_maj=date_mois(r["Mise à jour"]),
        )
        out.append(l)
    return out, stats


# --------------------------------------------------------------------------- La Rochelle
CATEGORIES_LR = [
    ("DONNEE_IDENTITE", "État civil, identité, données d'identification"),
    ("VIE_PERSONNELLE", "Vie personnelle"),
    ("VIE_PROFESSIONNELLE", "Vie professionnelle"),
    ("DONNEE_ECO_FINANCIER", "Informations d'ordre économique et financier"),
    ("DONNEE_CONNEXION", "Données de connexion"),
    ("DONNEE_LOCALISATION", "Données de localisation"),
    ("COOKIE_INTERNET", "Cookies et traceurs"),
    ("DONNEE_HAUT_PERSONNELLE", "Données hautement personnelles"),
    ("DONNEE_SENSIBLE", "Données sensibles (article 9)"),
    ("INFO_CONDAMNATION_INFRACTION", "Condamnations et infractions (article 10)"),
    ("NUMERO_IDENT_NAT", "Numéro d'inscription au répertoire (NIR)"),
]


def json_liste(v):
    try:
        x = json.loads(v or "[]")
        return [str(e) for e in x] if isinstance(x, list) else [str(x)]
    except json.JSONDecodeError:
        return [v]


def oui(v):
    return (v or "").strip().lower() == "oui"


def larochelle(rows, champs):
    out = []
    for r in rows:
        l = vide(champs)
        coord = ", ".join(x.strip() for x in r["RESPONSABLE_COORDONNEES"].splitlines() if x.strip())
        st = r["ROLE"].strip() == "Sous-traitance"
        tr = r["TRANSFERT_HORS_UE"].strip().lower()
        l.update(
            organisme_nom=propre(r["COLLECTIVITE"]),
            organisme_contact=coord,
            qualite="sous_traitant" if st else "responsable_traitement",
            # Pour les lignes de sous-traitance, la source met le client dans RESPONSABLE_CONJOINT
            responsable_traitement_nom=propre(r["RESPONSABLE_CONJOINT"]) if st else propre(r["COLLECTIVITE"]),
            responsable_traitement_contact="" if st else coord,
            activite_id=propre(r["TRAITEMENT_ID"]),
            domaine=propre(r["SERVICE_EN_CHARGE"]),
            activite_nom=propre(r["TRAITEMENT_NOM"]),
            finalites=liste([r["FINALITE_PRINCIPALE"]] + json_liste(r["SOUS_FINALITES"])),
            personnes_concernees=liste(json_liste(r["PERSONNE_CONCERNEE"])),
            categories_donnees=liste(lib for col, lib in CATEGORIES_LR if oui(r[col])),
            donnees_sensibles=sensibles(oui(r["DONNEE_SENSIBLE"]), oui(r["INFO_CONDAMNATION_INFRACTION"])),
            destinataires=liste(json_liste(r["DESTINATAIRE_INTERNE"]) + json_liste(r["DESTINATAIRE_EXTERNE"])
                                + json_liste(r["DESTINATAIRE_TIERS_AUTORISE"])),
            transfert_hors_ue={"oui": "oui", "non": "aucun"}.get(tr, ""),
            duree_conservation=propre(r["DELAIS_CONSERVATION"]),
            mesures_securite=propre(r["MESURE_SECURITE"]),
            date_maj=(r["DATE_REVISION"] or "")[:10],
            statut="actif",
        )
        out.append(l)
    return out


def ecrire(chemin, champs, lignes):
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--schema", required=True, type=Path)
    p.add_argument("--idf", required=True, type=Path)
    p.add_argument("--toulouse", required=True, type=Path)
    p.add_argument("--larochelle", required=True, type=Path)
    p.add_argument("--sortie", required=True, type=Path)
    a = p.parse_args()
    champs = [f["name"] for f in json.loads(a.schema.read_text(encoding="utf-8"))["fields"]]
    a.sortie.mkdir(parents=True, exist_ok=True)
    ecrire(a.sortie / "idf.csv", champs, idf(lire(a.idf, ";"), champs))
    t, stats = toulouse(lire(a.toulouse, ";"), champs)
    ecrire(a.sortie / "toulouse.csv", champs, t)
    ecrire(a.sortie / "larochelle.csv", champs, larochelle(lire(a.larochelle, ","), champs))
    print("Toulouse :", stats)


if __name__ == "__main__":
    main()
