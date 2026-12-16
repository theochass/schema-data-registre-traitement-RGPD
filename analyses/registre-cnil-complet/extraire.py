#!/usr/bin/env python3
"""Extrait le registre RGPD de la CNIL (PDF) dans le format du schéma registre-traitements.

Le PDF est converti en texte par pdftotext (poppler), en conservant la mise en page en deux
colonnes : rubrique à gauche, contenu à droite. Chaque fiche est découpée en rubriques, puis
chaque rubrique est convertie vers un ou plusieurs champs du schéma.

Usage :
    python3 extraire.py registre_rgpd_de_la_cnil.pdf --schema ../../schema.json \
        --sortie registre-cnil-complet.csv [--reference ../../exemple-valide.csv]

Avec --reference, les lignes déjà présentes dans ce fichier (activités reprises à la main) sont
gardées telles quelles, et un rapport compare l'extraction automatique à ces lignes.
Source : https://www.cnil.fr/fr/la-cnil-publie-son-registre-rgpd (version du 20 mai 2026).
"""
import argparse
import csv
import json
import re
import subprocess
import unicodedata
from pathlib import Path

# Rubriques du modèle de fiche CNIL : (clé, début du libellé)
RUBRIQUES = [
    ("responsable", r"Responsable\s+du\s+traitement\s+de"),
    ("dpo", r"Coordonnées\s+du\s+délégué\s+à\s+la"),
    ("coordonnees", r"Coordonnées"),
    ("finalites", r"Finalités\s+du\s+traitement\s*:?"),
    ("base", r"Bases?\s+juridiques?\s+du\s+traitement"),
    ("personnes", r"Catégories\s+de\s+personnes"),
    ("donnees", r"Catégories\s+de\s+données\s+traitées"),
    ("source", r"Source\s+des\s+données"),
    ("obligatoire", r"Caractère\s+obligatoire\s+ou"),
    ("destinataires", r"Catégories\s+de\s+destinataires\s+des"),
    ("transferts", r"Transferts\s+de\s+données\s+vers\s+un"),
    ("decision", r"Prise\s+de\s+décision\s+automatisée"),
    ("duree", r"Durée\s+de\s+conservation\s+des"),
    ("securite", r"Mesures\s+de\s+sécurité\s+techniques\s*/"),
    ("droits", r"Droits\s+des\s+personnes\s+concernées"),
    ("reclamation", r"Droit\s+d.introduire\s+une"),
    ("date", r"Date\s+de\s+dernière\s+mise\s+à\s+jour"),
]
# Suites de libellés sur plusieurs lignes (à retirer, la rubrique ne change pas)
SUITES = [r"données\s+à\s+caractère\s+personnel", r"concernées", r"\(DPD/DPO\)", r"protection\s+des\s+données",
          r"facultatif\s+du\s+recueil\s+des\s+données", r"et\s+conséquences\s+en\s+cas\s+de\s+non-",
          r"fourniture\s+des\s+données", r"réclamation\s+\(plainte\)\s+auprès\s+de", r"la\s+CNIL",
          r"internationale", r"ou\s+vers\s+une\s+organisation", r"pays\s+tiers\s+à\s+l.Union\s+européenne",
          r"organisationnelles\s+\(description", r"générale\)", r"données"]
PUCE = re.compile(r"^(?:[-•▪●]|o)\s+")
TITRE = re.compile(r"^\s*Activité\s+(\d+\.\d+)\.?\s*[-\u2013]\s*(.*)$")
DOMAINE = re.compile(r"^\s*Activité\s+(\d+)\s*[-\u2013]\s*(.*?)\s*(?:\.{4,}.*)?$")
PARASITE = re.compile(r"^\s*(\d{1,3}|REGISTRE DES TRAITEMENTS MIS EN ŒUVRE PAR LA CNIL)\s*$")


def propre(s):
    s = unicodedata.normalize("NFC", s).replace("’", "'").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def texte_pdf(pdf):
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                          capture_output=True, text=True).stdout.replace("\f", "").split("\n")


def decouper(lignes):
    """Renvoie {id: {titre, domaine, rubriques: {clé: [lignes de contenu]}}}."""
    debut = next(i for i, l in enumerate(lignes) if TITRE.match(l) and i > 100 and "...." not in l)
    domaines, titres_tdm = {}, {}
    sommaire = lignes[:debut]
    for n, l in enumerate(sommaire):
        m = DOMAINE.match(l)
        if m and "...." in l and not TITRE.match(l):
            domaines[m.group(1)] = propre(m.group(2))
        m = TITRE.match(l)
        if m:
            texte = m.group(2) if "...." in l else m.group(2) + " " + sommaire[n + 1]
            titres_tdm[m.group(1)] = propre(re.sub(r"\s*\.{3,}.*$", "", texte))
    fiches, cur, rub, titre_ouvert = {}, None, None, False
    for l in lignes[debut:]:
        if PARASITE.match(l) or (DOMAINE.match(l) and not TITRE.match(l)):
            continue
        m = TITRE.match(l)
        if m:
            cur = m.group(1)
            fiches[cur] = {"titre": m.group(2).strip(), "domaine": domaines.get(cur.split(".")[0], ""),
                           "rubriques": {}}
            rub, titre_ouvert = None, True
            continue
        if cur is None or not l.strip():
            continue
        if not l[0].isspace():  # ligne de libellé (colonne de gauche)
            titre_ouvert = False
            reste = l
            for cle, motif in RUBRIQUES:
                mm = re.match(motif, l, re.I)
                if mm:
                    rub = cle
                    reste = l[mm.end():]
                    break
            else:
                for motif in SUITES:
                    mm = re.match(motif, l, re.I)
                    if mm:
                        reste = l[mm.end():]
                        break
            if rub and reste.strip():
                fiches[cur]["rubriques"].setdefault(rub, []).append(reste.strip())
            continue
        if titre_ouvert and rub is None:  # titre sur deux lignes
            fiches[cur]["titre"] += " " + l.strip()
            continue
        if rub:
            fiches[cur]["rubriques"].setdefault(rub, []).append(l.strip())
    for id_, f in fiches.items():
        f["titre"] = titres_tdm.get(id_) or propre(f["titre"])
    return fiches


def nettoyer(s):
    return re.sub(r"\s*[;,.]\s*$", "", propre(re.sub(r"(\w)- (\w)", r"\1-\2", s)))


def elements(lignes, intro=True):
    """Regroupe des lignes en éléments de liste (puces, « Finalité n »).

    Un texte hors puce terminé par « : » et suivi de puces est un intertitre : ses puces sont
    regroupées en un seul élément « Intertitre : a, b, c ». L'introduction « Dans la limite de
    leurs besoins respectifs, sont destinataires... : » est ignorée.
    """
    segments = []  # [type, texte] avec type « puce » ou « texte »
    for l in lignes:
        l = l.strip()
        mf = re.match(r"^Finalité\s+\d+\s+(.*)$", l)
        mp = PUCE.match(l)
        if mf or mp:
            segments.append(["puce", mf.group(1) if mf else l[mp.end():]])
        elif segments and segments[-1][0] == "puce" and not re.search(r"[.;:]$", segments[-1][1]):
            segments[-1][1] += " " + l
        elif segments and segments[-1][0] == "texte" and not segments[-1][1].endswith(":"):
            segments[-1][1] += " " + l
        else:
            segments.append(["texte", l])
    items, groupe, membres = [], None, []

    def fermer():
        if groupe is not None:
            items.append(f"{groupe} : {', '.join(membres)}" if membres else groupe)
    for genre, texte in segments:
        texte = nettoyer(texte) if genre == "puce" else propre(re.sub(r"(\w)- (\w)", r"\1-\2", texte))
        if genre == "texte" and texte.endswith(":"):
            fermer()
            if intro and re.match(r"dans la limite|sont destinataires", texte, re.I):
                groupe, membres = None, []
            else:
                groupe, membres = texte[:-1].strip(), []
        elif genre == "puce" and groupe is not None:
            membres.append(texte)
        else:
            fermer()
            groupe, membres = None, []
            items.append(nettoyer(texte))
    fermer()
    return [i for i in items if i]


def paragraphe(lignes):
    return propre(re.sub(r"(\w)- (\w)", r"\1-\2", " ".join(l.strip() for l in lignes)))


def majuscule(s):
    return s[:1].upper() + s[1:]


CODES_6 = {"a": "consentement", "b": "contrat", "c": "obligation_legale", "d": "interets_vitaux",
           "e": "mission_interet_public", "f": "interet_legitime"}
DROITS = [(r"opposition", "opposition"), (r"accès", "acces"), (r"rectification", "rectification"),
          (r"effacement", "effacement"), (r"limitation", "limitation"), (r"portabilité", "portabilite"),
          (r"post[- ]mortem|directives", "directives_post_mortem"),
          (r"retrait\s+du\s+consentement|retirer\s+(?:votre|son)\s+consentement", "retrait_consentement")]
ART9 = r"santé|médical|handicap|opinions?\s+politiques?|\bpartis?\b|religi|philosophi|syndica|origine\s+(?:raciale|ethnique)|orientation\s+sexuelle|vie\s+sexuelle|biométri|génétique|données\s+sensibles|articles?\s+9\b"
ART10 = r"infraction|condamnation|casier\s+judiciaire|mesures?\s+de\s+sûreté|articles?\s+(?:9\s+et\s+)?10\b|pénal"


def convertir(id_, f, champs, constantes):
    r = f["rubriques"]
    l = {c: "" for c in champs}
    l.update(constantes)
    base = paragraphe(r.get("base", []))
    codes = []
    for lettre in re.findall(r"6\s*\(?\s*1\s*\)?\s*\(?([a-f])\)?", base):
        if CODES_6[lettre] not in codes:
            codes.append(CODES_6[lettre])
    tr = paragraphe(r.get("transferts", []))
    if re.search(r"aucun\s+transfert|ne\s+prévoit\s+pas\s+de\s+transfert|n.est\s+réalisé", tr, re.I) and not re.search(r"peuvent|peut\s+nécessiter|susceptibles", tr, re.I):
        transfert = "aucun"
    elif re.search(r"susceptibles?\s+d.être\s+accessibles?|sont\s+transférées|transfert\s+est\s+réalisé", tr, re.I):
        transfert = "oui"
    elif tr:
        transfert = "possible"
    else:
        transfert = ""
    dec = paragraphe(r.get("decision", []))
    automatisee = bool(dec) and (not re.search(r"ne\s+prévoit\s+pas|pas\s+de\s+prise\s+de\s+décision|aucune\s+prise", dec, re.I)
                                 or bool(re.search(r"hormis|sauf|à\s+l.exception", dec, re.I)))
    droits_txt = paragraphe(r.get("droits", []))
    droits = [code for motif, code in sorted(DROITS, key=lambda d: (re.search(d[0], droits_txt, re.I) or re.search("$", droits_txt)).start()) if re.search(motif, droits_txt, re.I)]
    donnees = elements(r.get("donnees", []))
    texte_donnees = " ".join(donnees)
    a9, a10 = bool(re.search(ART9, texte_donnees, re.I)), bool(re.search(ART10, texte_donnees, re.I))
    destinataires = [majuscule(re.sub(r"^(?:les|le|la|l')\s*(?!cas\b)(?=\w)", "", d, flags=re.I)) for d in elements(r.get("destinataires", []))]
    sous_traitants = [d for d in destinataires if re.search(r"prestataire|hébergeur|éditeur", d, re.I)]
    date = re.search(r"(\d{2})/(\d{2})/(\d{4})", " ".join(r.get("date", [])))
    l.update(
        activite_id=id_,
        domaine=f["domaine"],
        activite_nom=f["titre"],
        finalites=" | ".join(elements(r.get("finalites", []))),
        base_legale=" | ".join(codes),
        base_legale_precision=base,
        personnes_concernees=" | ".join(elements(r.get("personnes", []))),
        categories_donnees=" | ".join(donnees),
        donnees_sensibles={(False, False): "aucune", (True, False): "article_9", (False, True): "article_10",
                           (True, True): "articles_9_et_10"}[(a9, a10)],
        source_donnees=" | ".join(elements(r.get("source", []))),
        caractere_obligatoire=paragraphe(r.get("obligatoire", [])),
        destinataires=" | ".join(destinataires),
        sous_traitants=" | ".join(sous_traitants),
        transfert_hors_ue=transfert,
        transfert_hors_ue_precision="" if transfert == "aucun" else tr,
        decision_automatisee="true" if automatisee else "false",
        decision_automatisee_precision=dec if automatisee else "",
        duree_conservation=" | ".join(elements(r.get("duree", []), intro=False)) if any(PUCE.match(x.strip()) for x in r.get("duree", [])) else paragraphe(r.get("duree", [])),
        mesures_securite=paragraphe(r.get("securite", [])),
        droits_personnes=" | ".join(droits),
        date_maj=f"{date.group(3)}-{date.group(2)}-{date.group(1)}" if date else "",
    )
    return l


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pdf", type=Path)
    p.add_argument("--schema", required=True, type=Path)
    p.add_argument("--sortie", required=True, type=Path)
    p.add_argument("--reference", type=Path)
    p.add_argument("--brut", type=Path, help="écrit aussi l'extraction automatique seule (sans reprise des lignes de référence)")
    a = p.parse_args()
    champs = [f["name"] for f in json.loads(a.schema.read_text(encoding="utf-8"))["fields"]]
    ref = {}
    if a.reference:
        with a.reference.open(encoding="utf-8", newline="") as h:
            ref = {r["activite_id"]: r for r in csv.DictReader(h)}
    modele = next(iter(ref.values())) if ref else {}
    constantes = {c: modele.get(c, "") for c in ("organisme_siret", "organisme_nom", "organisme_contact",
                  "responsable_traitement_nom", "responsable_traitement_contact", "dpo_contact",
                  "droits_exercice_url", "fiche_url")}
    constantes.update(qualite="responsable_traitement", statut="actif")
    fiches = decouper(texte_pdf(a.pdf))
    brut = [convertir(i, f, champs, constantes) for i, f in fiches.items()]
    # Un domaine garde une seule graphie : celle des lignes de référence quand il y en a
    graphie = {i.split(".")[0]: r["domaine"] for i, r in ref.items()}
    for l in brut:
        l["domaine"] = graphie.get(l["activite_id"].split(".")[0], l["domaine"])
    final = [ref.get(l["activite_id"], l) for l in brut]
    for chemin, lignes in ((a.sortie, final), (a.brut, brut)):
        if chemin:
            with chemin.open("w", encoding="utf-8", newline="") as h:
                w = csv.DictWriter(h, fieldnames=champs, lineterminator="\n")
                w.writeheader()
                w.writerows(lignes)
    print(f"{len(fiches)} fiches extraites, dont {sum(1 for l in brut if l['activite_id'] in ref)} reprises de la référence")


if __name__ == "__main__":
    main()
