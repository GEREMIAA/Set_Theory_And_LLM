#!/usr/bin/env python3
"""2. LES SUITES : un texte est une suite de jetons. V* = V¹ ∪ V² ∪ V³ ∪ …
Il y a |V|ⁿ textes de n jetons : on mesure à quelle vitesse ce nombre grandit."""
import math
from commun import enregistrer, fr, jetons

V = len(jetons())
L = math.log10(V)
print(f"|V| = {fr(V, 0)}  (10 puissance {fr(L, 2)})")
lignes = []
for n in (1, 2, 3, 5, 10, 16, 100, 1000, 32768):
    exp = n * L
    exact = V ** n if n <= 3 else None
    print(f"   textes de {n:>5d} jetons : " + (f"{fr(exact, 0)}" if exact else f"environ 10 puissance {fr(exp, 0)}"))
    lignes.append({"n": n, "log10": exp})
n_univers = math.ceil(80 / L)
print(f"\nDès {n_univers} jetons (une phrase), il y a plus de textes possibles que d'atomes dans l'univers visible (10 puissance 80).")
print("32 768 jetons, c'est la longueur de texte que Qwen 2.5 peut lire d'un coup : le nombre de textes possibles a "
      f"{fr(32768 * L, 0)} chiffres.")
print("Et pourtant V* reste « dénombrable » : voir 04_cardinal.py.")
enregistrer("02_suites", {"V": V, "log10_V": L, "tailles": lignes, "jetons_pour_depasser_univers": n_univers})
