#!/usr/bin/env python3
"""7. L'ORDRE : l'attention « causale ». Le jeton n° i ne regarde que les jetons n° j ≤ i.
On le MESURE de deux façons sur le vrai modèle :
(a) les poids d'attention au-dessus de la diagonale valent exactement 0 ;
(b) changer la fin d'une phrase ne change rien à ce que le modèle calcule pour le début."""
import torch
from commun import PHRASE, enregistrer, fr, jetons, modele

tok, mod = jetons(), modele()
e = tok(PHRASE, return_tensors="pt")
mots = [tok.decode([i]) for i in e["input_ids"][0].tolist()]
with torch.no_grad():
    s = mod(**e, output_attentions=True)
A = torch.stack(s.attentions)[:, 0]            # couches x têtes x n x n
n = A.shape[-1]
haut = torch.triu(torch.ones(n, n, dtype=torch.bool), 1)
print(f"« {PHRASE} » : {n} jetons, {A.shape[0]} couches x {A.shape[1]} têtes d'attention = {A.shape[0] * A.shape[1]} tableaux {n} x {n}")
print(f"(a) plus grand poids AU-DESSUS de la diagonale (regarder le futur) : {A[..., haut].abs().max().item()}")
print(f"    chaque ligne est une distribution : somme entre {A.sum(-1).min().item():.6f} et {A.sum(-1).max().item():.6f}")
print(f"    la relation « i voit j » contient {int((~haut).sum())} couples sur {n * n} : exactement n(n+1)/2 = {n * (n + 1) // 2}")

autre = PHRASE.rsplit(" ", 2)[0] + " cette nuit"
e2 = tok(autre, return_tensors="pt")
with torch.no_grad():
    l2 = mod(**e2).logits[0]
commun_ = 0
for a, b in zip(e["input_ids"][0].tolist(), e2["input_ids"][0].tolist()):
    if a != b:
        break
    commun_ += 1
ecart = (s.logits[0, :commun_] - l2[:commun_]).abs().max().item()
print(f"(b) on remplace la fin par « cette nuit » : les {commun_} premiers jetons sont les mêmes ;")
print(f"    écart maximal sur les calculs du modèle à ces {commun_} places : {ecart}")
print(f"    et à la place suivante (la première qui voit le changement) : {(s.logits[0, commun_] - l2[commun_]).abs().max().item():.2f}")

moy = A[-1].mean(0)                             # dernière couche, moyenne des têtes
cible = next(i for i, m in enumerate(mots) if m.endswith("roid"))   # « froid » = 2 jetons : « f » + « roid »
vus = sorted(((mots[j], moy[cible, j].item()) for j in range(cible + 1)), key=lambda t: -t[1])[:5]
print(f"\nDernière couche : ce que regarde le plus « froid » :", ", ".join(f"{m.strip()!r} {fr(100 * x)} %" for m, x in vus))
print("C'est une relation d'ORDRE : réflexive (i voit i), antisymétrique, transitive, et totale.")
enregistrer("07_ordre", {"phrase": PHRASE, "jetons": mots, "couches": A.shape[0], "tetes": A.shape[1],
                         "max_au_dessus_diagonale": A[..., haut].abs().max().item(),
                         "couples": int((~haut).sum()), "prefixe_commun": commun_, "ecart_prefixe": ecart,
                         "attention_derniere_couche": [[round(x, 4) for x in l] for l in moy.tolist()],
                         "froid_regarde": vus})
