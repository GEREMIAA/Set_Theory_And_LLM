#!/usr/bin/env python3
"""4. LE CARDINAL : V* est infini mais DÉNOMBRABLE (cardinal ℵ₀) : on peut numéroter tous les textes.
On construit la bijection textes <-> entiers (numération « bijective » en base |V|) et on la teste.
Les nombres réels, eux, ne se numérotent pas (cardinal 2^ℵ₀) : voir 05_diagonale.py."""
from commun import MODELE, PHRASE, enregistrer, fr, jetons

tok = jetons()
V = len(tok)


def numero(ids):            # suite de jetons -> entier ≥ 0 (la suite vide a le numéro 0)
    n = 0
    for i in ids:
        n = n * V + i + 1
    return n


def suite(n):               # entier -> suite de jetons (l'inverse exact)
    ids = []
    while n > 0:
        n, r = divmod(n - 1, V)
        ids.append(r)
    return ids[::-1]


ids = tok.encode(PHRASE)
n = numero(ids)
print(f"« {PHRASE} »\n   porte le numéro {n}\n   ({len(str(n))} chiffres)")
print("   retour : numéro -> texte :", tok.decode(suite(n)) == PHRASE)
ok = all(numero(suite(k)) == k for k in list(range(2000)) + [V, V + 1, V * V, V ** 3 + 12345, 10 ** 40 + 7])
print("   chaque entier donne un texte et un seul (testé sur 2 005 entiers) :", ok)
for k in (1, 1000, 151666, 10 ** 12):
    print(f"   texte n° {k} : {tok.decode(suite(k))!r}")
from transformers import AutoConfig
d = AutoConfig.from_pretrained(MODELE).hidden_size
print(f"\nDans le modèle, chaque jeton devient un point de ℝ^{d} ({d} nombres réels) : un espace continu, de cardinal 2^ℵ₀.")
print(f"Honnêteté : l'ordinateur n'a pas de vrais réels. Avec {d} nombres de 32 bits, il n'y a « que » 2^{32 * d} points possibles :")
print("c'est fini. Le continu est le modèle mathématique ; la machine en est une approximation.")
enregistrer("04_cardinal", {"V": V, "phrase": PHRASE, "numero": str(n), "chiffres": len(str(n)),
                            "aller_retour": tok.decode(suite(n)) == PHRASE, "bijection_testee": ok,
                            "dimension": d, "bits_par_point": 32 * d})
