#!/usr/bin/env python3
"""Contrôle complémentaire d'un fichier « registre des activités de traitement ».

Vérifie d'abord la conformité au Table Schema (schema.json) avec frictionless,
puis les règles de cohérence que Table Schema ne sait pas exprimer :

- R1  transfert_hors_ue ∈ {oui, possible}  ⇒ transfert_hors_ue_precision renseigné
- R2  decision_automatisee = true           ⇒ decision_automatisee_precision renseigné
- R3  qualite = responsable_conjoint        ⇒ responsable_conjoint_nom renseigné
- R4  qualite = sous_traitant               ⇒ responsable_traitement_nom ≠ organisme_nom
                                              (le RT est le client, une ligne par client)
- R5  base_legale contient consentement     ⇒ droits_personnes contient retrait_consentement
                                              (si droits_personnes est renseigné)
- A1  avertissement : duree_conservation vide (article 30.1.f, « dans la mesure du possible »)
- A2  avertissement : mesures_securite vide (article 30.1.g, « dans la mesure du possible »)
- A3  avertissement : dpo_contact vide (article 30.1.a, « le cas échéant » ; obligatoire
                      pour les organismes publics, article 37.1.a)

Usage :
    python3 validate.py mon-registre.csv [--schema schema.json]
Code de retour : 0 si aucune erreur (les avertissements n'empêchent pas la réussite).
Sans frictionless, seules les règles sont contrôlées, et le résultat l'indique.
"""
import argparse
import csv
import sys
from pathlib import Path


def charger(chemin: Path):
    with chemin.open(encoding="utf-8", newline="") as f:
        extrait = f.read(4096)
        f.seek(0)
        # Seul le séparateur est deviné : les guillemets suivent la règle CSV standard
        # (guillemet doublé dans une cellule), que le Sniffer peut mal deviner.
        try:
            separateur = csv.Sniffer().sniff(extrait, delimiters=",;").delimiter
        except csv.Error:
            separateur = ","
        return list(csv.DictReader(f, delimiter=separateur))


def vide(v) -> bool:
    return v is None or str(v).strip() == ""


def controler(lignes):
    erreurs, avertissements = [], []
    for n, l in enumerate(lignes, start=2):  # ligne 1 = en-tête
        ident = f"ligne {n} (activite_id={l.get('activite_id', '?')})"
        tr = (l.get("transfert_hors_ue") or "").strip()
        if tr in ("oui", "possible") and vide(l.get("transfert_hors_ue_precision")):
            erreurs.append(f"{ident} : R1 transfert_hors_ue={tr} sans transfert_hors_ue_precision")
        da = (l.get("decision_automatisee") or "").strip().lower()
        if da in ("true", "oui", "1") and vide(l.get("decision_automatisee_precision")):
            erreurs.append(f"{ident} : R2 decision_automatisee=true sans decision_automatisee_precision")
        q = (l.get("qualite") or "").strip()
        if q == "responsable_conjoint" and vide(l.get("responsable_conjoint_nom")):
            erreurs.append(f"{ident} : R3 qualite=responsable_conjoint sans responsable_conjoint_nom")
        if q == "sous_traitant":
            rt = (l.get("responsable_traitement_nom") or "").strip()
            if rt == (l.get("organisme_nom") or "").strip():
                erreurs.append(f"{ident} : R4 qualite=sous_traitant mais responsable_traitement_nom = organisme_nom")
            if "|" in rt:
                erreurs.append(f"{ident} : R4 qualite=sous_traitant avec plusieurs RT sur une ligne ; une ligne par RT client")
        bl = l.get("base_legale") or ""
        dp = l.get("droits_personnes") or ""
        if "consentement" in bl and not vide(dp) and "retrait_consentement" not in dp:
            erreurs.append(f"{ident} : R5 base_legale contient consentement mais droits_personnes sans retrait_consentement")
        if vide(l.get("duree_conservation")):
            avertissements.append(f"{ident} : A1 duree_conservation vide")
        if vide(l.get("mesures_securite")):
            avertissements.append(f"{ident} : A2 mesures_securite vide")
        if vide(l.get("dpo_contact")):
            avertissements.append(f"{ident} : A3 dpo_contact vide")
    return erreurs, avertissements


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fichier", type=Path)
    p.add_argument("--schema", type=Path, default=Path(__file__).with_name("schema.json"))
    args = p.parse_args()

    # 1. Table Schema
    try:
        from frictionless import validate, system  # type: ignore
        system.trusted = True  # autorise les chemins absolus
    except ImportError:
        print("frictionless non installé (pip install frictionless) : contrôle Table Schema non effectué", file=sys.stderr)
        ok_schema = None
    else:
        rapport = validate(str(args.fichier), schema=str(args.schema))
        ok_schema = rapport.valid
        if not ok_schema:
            print("Erreurs Table Schema :")
            for t in rapport.tasks:
                for e in t.errors:
                    print(f"  - {e.message}")
    # 2. Règles conditionnelles
    erreurs, avertissements = controler(charger(args.fichier))
    for a in avertissements:
        print(f"AVERTISSEMENT {a}")
    for e in erreurs:
        print(f"ERREUR {e}")
    etat = "non vérifié (frictionless absent)" if ok_schema is None else ("OK" if ok_schema else "KO")
    print(f"\n{len(erreurs)} erreur(s) de cohérence, {len(avertissements)} avertissement(s), Table Schema : {etat}")
    sys.exit(0 if ok_schema is not False and not erreurs else 1)


if __name__ == "__main__":
    main()
