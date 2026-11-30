#!/usr/bin/env python3
"""1. L'ENSEMBLE : le vocabulaire V d'un LLM est un ensemble fini de jetons.
On le compte, on vérifie que c'est bien un ensemble (pas de doublon), et on regarde
comment une phrase française est découpée en éléments de V."""
import re
from commun import PHRASE, enregistrer, fr, jetons

tok = jetons()
voc = tok.get_vocab()                       # dictionnaire jeton -> numéro
V = len(voc)
print(f"|V| = {fr(V, 0)} jetons")
print("pas de doublon :", len(set(voc.values())) == V == len(set(voc)), "(chaque jeton a un seul numéro, chaque numéro un seul jeton)")

textes = {i: tok.decode([i]) for i in voc.values()}
familles = {"lettres latines seulement": 0, "contient un caractère chinois": 0, "chiffres seulement": 0, "autres": 0}
for t in textes.values():
    s = t.strip()
    if s and re.fullmatch(r"[A-Za-zÀ-ÿ]+", s):
        familles["lettres latines seulement"] += 1
    elif re.search(r"[一-鿿]", s):
        familles["contient un caractère chinois"] += 1
    elif s.isdigit():
        familles["chiffres seulement"] += 1
    else:
        familles["autres"] += 1
for k, n in familles.items():
    print(f"   {k:32s} {fr(n, 0):>8s}  ({fr(100 * n / V)} %)")

ids = tok.encode(PHRASE)
morceaux = [tok.decode([i]) for i in ids]
print(f"\n« {PHRASE} »\n   {len(PHRASE.split())} mots -> {len(ids)} jetons :", " | ".join(morceaux))
long_ = "anticonstitutionnellement"
print(f"« {long_} » -> {len(tok.encode(long_))} jetons :", " | ".join(tok.decode([i]) for i in tok.encode(long_)))
enregistrer("01_ensemble", {"V": V, "sans_doublon": len(set(voc.values())) == V, "familles": familles,
                            "phrase": PHRASE, "mots": len(PHRASE.split()), "jetons": morceaux,
                            "mot_long": [tok.decode([i]) for i in tok.encode(long_)]})
