#!/usr/bin/env python3
"""5. LA DIAGONALE de Cantor : aucune liste ne contient toutes les suites de 0 et de 1.
(a) On le montre sur une liste : la suite « diagonale inversée » n'y est jamais.
(b) Conséquence pour un LLM : il y a beaucoup plus de fonctions « contexte -> jeton suivant »
    que de réglages possibles du modèle. Simple comptage (principe des tiroirs)."""
import math
import random
from commun import MODELE, enregistrer, fr, jetons

rnd = random.Random(2026)
N = 12
liste = [[rnd.randint(0, 1) for _ in range(N)] for _ in range(N)]
diag = [1 - liste[i][i] for i in range(N)]
for i, l in enumerate(liste):
    print("  ", " ".join(f"[{b}]" if j == i else f" {b} " for j, b in enumerate(l)))
print("   " + " ".join(f" {b} " for b in diag), "  <- la diagonale, inversée")
print("   elle diffère de la ligne i à la place i. Est-elle dans la liste ?", "oui" if diag in liste else "non")
print("   La même recette marche pour TOUTE liste, même infinie : les suites infinies de 0 et de 1 ne se numérotent pas.")

# (b) comptage
from huggingface_hub import hf_hub_download
from safetensors import safe_open
P, bits = 0, 0
with safe_open(hf_hub_download(MODELE, "model.safetensors"), "pt") as f:
    for k in f.keys():
        t = f.get_slice(k)
        n = math.prod(t.get_shape())
        P += n
        bits += n * {"BF16": 16, "F16": 16, "F32": 32}[t.get_dtype()]
V = len(jetons())
print(f"\nLe petit modèle a {fr(P, 0)} réglages (paramètres), écrits sur {fr(bits, 0)} bits en tout.")
print(f"Il existe donc au plus 2^{fr(bits, 0)} modèles différents de cette forme.")
lignes = []
for n in (1, 2, 3):
    b = V ** n * math.log2(V)   # log2 du nombre de fonctions Vⁿ -> V
    print(f"   fonctions « {n} jeton(s) -> jeton suivant » : 2^{fr(b, 0)}  " + ("(moins que de modèles)" if b < bits else "(PLUS que de modèles)"))
    lignes.append({"n": n, "log2_fonctions": b})
print("Dès 2 jetons de contexte, presque aucune de ces fonctions n'est atteignable par ce modèle,")
print("quel que soit l'entraînement. Un LLM est un point dans un ensemble immensément plus grand que lui.")
enregistrer("05_diagonale", {"liste": liste, "diagonale_inversee": diag, "dans_la_liste": diag in liste,
                             "parametres": P, "bits": bits, "fonctions": lignes})
