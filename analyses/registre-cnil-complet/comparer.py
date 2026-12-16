"""Compare l'extraction automatique aux lignes reprises à la main (exemple-valide.csv).

Usage :
    python3 extraire.py registre_rgpd_de_la_cnil.pdf --schema ../../schema.json \
        --reference ../../exemple-valide.csv --sortie registre-cnil-complet.csv --brut extraction-brute.csv
    python3 comparer.py extraction-brute.csv ../../exemple-valide.csv
"""
import csv, re, sys, unicodedata
from collections import defaultdict
brut = {r["activite_id"]: r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8", newline=""))}
ref = {r["activite_id"]: r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8", newline=""))}
def mots(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return {w for w in re.findall(r"[a-z0-9]+", s) if len(w) > 3}
codes = ["qualite", "base_legale", "donnees_sensibles", "transfert_hors_ue", "decision_automatisee", "droits_personnes", "date_maj", "statut", "activite_nom"]
textes = ["finalites", "base_legale_precision", "personnes_concernees", "categories_donnees", "source_donnees", "caractere_obligatoire", "destinataires", "sous_traitants", "transfert_hors_ue_precision", "decision_automatisee_precision", "duree_conservation", "mesures_securite"]
print(f"{'champ codé':28} identiques sur {len(ref)}")
ecarts = defaultdict(list)
for c in codes:
    ok = 0
    for i, r in ref.items():
        a, b = brut[i][c], r[c]
        if c == "droits_personnes": a, b = set(a.split(" | ")), set(b.split(" | "))
        if c == "activite_nom": a, b = a.replace("’", "'").strip(), b.replace("’", "'").strip()
        if a == b: ok += 1
        else: ecarts[c].append((i, brut[i][c][:60], r[c][:60]))
    print(f"  {c:26} {ok}")
print(f"\n{'champ texte':28} part des mots de la référence retrouvés dans l'extraction (moyenne)")
for c in textes:
    vals = []
    for i, r in ref.items():
        m = mots(r[c])
        if m: vals.append(len(m & mots(brut[i][c])) / len(m))
    print(f"  {c:26} {100*sum(vals)/len(vals):.0f} % (sur {len(vals)} fiches où la référence est remplie)" if vals else f"  {c:26} référence vide partout")
print("\nÉcarts sur les champs codés :")
for c, l in ecarts.items():
    for x in l: print(f"  {c} [{x[0]}] extraction={x[1]!r} | référence={x[2]!r}")
