#!/usr/bin/env python3
"""Bilan de validation des registres transposés : erreurs par champ et taux de remplissage.

Usage : python3 bilan.py --depot ../.. sorties/idf.csv sorties/toulouse.csv sorties/larochelle.csv
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from frictionless import system, validate

system.trusted = True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--depot", required=True, type=Path)
    p.add_argument("fichiers", nargs="+", type=Path)
    a = p.parse_args()
    sys.path.insert(0, str(a.depot))
    from validate import charger, controler  # noqa: E402

    schema_path = a.depot / "schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    obligatoires = {f["name"] for f in schema["fields"] if f.get("constraints", {}).get("required")}
    bilan = {}
    for fic in a.fichiers:
        rapport = validate(str(fic), schema=str(schema_path), limit_errors=100000)
        erreurs = Counter()
        lignes_ko = set()
        for t in rapport.tasks:
            for e in t.errors:
                champ = getattr(e, "field_name", None) or "(ligne)"
                erreurs[f"{e.type} : {champ}"] += 1
                if getattr(e, "row_number", None):
                    lignes_ko.add(e.row_number)
        lignes = charger(fic)
        err_r, av = controler(lignes)
        regles = Counter(x.split(" : ")[1].split(" ")[0] for x in err_r)
        avert = Counter(x.split(" : ")[1].split(" ")[0] for x in av)
        lignes_ko |= {int(x.split(" ")[1]) for x in err_r}
        n = len(lignes)
        remplissage = {c: round(100 * sum(1 for l in lignes if (l.get(c) or "").strip()) / n)
                       for c in [f["name"] for f in schema["fields"]]}
        bilan[fic.stem] = {
            "lignes": n,
            "lignes_sans_erreur": n - len(lignes_ko),
            "erreurs_table_schema": dict(erreurs),
            "erreurs_regles": dict(regles),
            "avertissements": dict(avert),
            "remplissage_pct": remplissage,
        }
        print(f"\n=== {fic.name} : {n} lignes, {n - len(lignes_ko)} sans aucune erreur")
        for k, v in erreurs.most_common():
            print(f"  Table Schema  {v:4} × {k}")
        for k, v in regles.most_common():
            print(f"  Règle         {v:4} × {k}")
        for k, v in avert.most_common():
            print(f"  Avertissement {v:4} × {k}")
        vides_obl = [c for c in obligatoires if remplissage[c] < 100]
        print("  Obligatoires incomplets :", {c: remplissage[c] for c in vides_obl} or "aucun")
    Path(a.fichiers[0]).parent.joinpath("bilan.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
