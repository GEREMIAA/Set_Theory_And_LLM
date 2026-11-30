#!/usr/bin/env python3
"""3. LA FONCTION : un LLM est une fonction f : V* -> Δ(V).
À un texte, il associe UNE distribution de probabilités sur le jeton suivant.
On vérifie : même entrée -> même sortie ; les probabilités sont positives et leur somme vaut 1."""
import math
import torch
from commun import enregistrer, fr, jetons, modele

tok, mod = jetons(), modele()
texte = "Le chat dort sur le"


def f(t):
    with torch.no_grad():
        return torch.softmax(mod(**tok(t, return_tensors="pt")).logits[0, -1].double(), -1)


p, p2 = f(texte), f(texte)
V = len(tok)
print(f"f(« {texte} ») = une liste de {fr(len(p), 0)} probabilités : une par jeton de V ({fr(V, 0)}),")
print(f"   plus {len(p) - V} cases de réserve que le modèle n'utilise pas (probabilité totale {p[V:].sum().item():.1e})")
print("   même entrée, même sortie :", bool(torch.equal(p, p2)))
print(f"   somme = {p.sum().item():.12f}   plus petite = {p.min().item():.2e} (aucune n'est nulle : {bool((p > 0).all())})")
tri = torch.argsort(p, descending=True)
haut = [(tok.decode([i]), p[i].item()) for i in tri[:8].tolist()]
for t, x in haut:
    print(f"   {t!r:14s} {fr(100 * x)} %")
cumul = torch.cumsum(p[tri], 0)
n90 = int((cumul < 0.9).sum()) + 1
H = -(p * p.log2()).sum().item()
print(f"   {n90} jetons suffisent pour 90 % de la probabilité ; entropie {fr(H, 2)} bits (maximum possible : {fr(math.log2(len(p)), 2)})")
autre = "Le chat dort sur la"
q = f(autre)
print(f"\nAutre entrée, autre image : f(« {autre} ») préfère {tok.decode([int(q.argmax())])!r} ({fr(100 * q.max().item())} %)")
enregistrer("03_fonction", {"texte": texte, "taille_sortie": len(p), "V": V, "masse_reserve": p[V:].sum().item(), "deterministe": bool(torch.equal(p, p2)),
                            "somme": p.sum().item(), "minimum": p.min().item(), "premiers": haut,
                            "jetons_pour_90": n90, "entropie_bits": H,
                            "autre": {"texte": autre, "prefere": tok.decode([int(q.argmax())]), "p": q.max().item()}})
