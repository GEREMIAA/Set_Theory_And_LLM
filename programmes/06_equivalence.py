#!/usr/bin/env python3
"""6. L'ÉQUIVALENCE : dans le modèle, chaque jeton est un point ; des mots voisins par le sens sont
des points voisins. « Être voisin » est-il une relation d'équivalence (réflexive, symétrique, TRANSITIVE) ?
On mesure : non, la transitivité casse. Il faut la « fermer » pour obtenir de vraies classes."""
import itertools
import re
import torch
from commun import enregistrer, fr, jetons, modele

tok, mod = jetons(), modele()
E = torch.nn.functional.normalize(mod.get_input_embeddings().weight.detach().float(), dim=1)


def un_jeton(mot):
    i = tok.encode(" " + mot)
    return i[0] if len(i) == 1 else None


print("Les plus proches voisins (cosinus) de quelques mots :")
voisins = {}
for mot in ["chat", "Paris", "lundi", "rouge", "trois", "roi"]:
    i = un_jeton(mot)
    if i is None:
        print(f"   {mot} : pas un jeton unique"); continue
    c = E @ E[i]
    v = [(tok.decode([j]).strip(), round(c[j].item(), 2)) for j in torch.argsort(c, descending=True)[1:9].tolist()]
    voisins[mot] = v
    print(f"   {mot:6s} -> " + ", ".join(f"{t} ({x})" for t, x in v))

# un échantillon de mots : jetons « espace + lettres minuscules », au moins 4 lettres
ids = [i for i in range(len(tok)) if re.fullmatch(r" [a-zà-ÿ]{4,}", tok.decode([i]))][:6000]
S = E[ids] @ E[ids].T
bilan = []
print(f"\nSur {len(ids)} mots : x ~ y si leur cosinus dépasse un seuil. Réflexive et symétrique par construction. Transitive ?")
for seuil in (0.5, 0.4, 0.3):
    R = (S >= seuil)
    R.fill_diagonal_(False)
    Rf = R.float()
    chemins = (Rf @ Rf)                       # nombre de y avec x~y et y~z
    chemins.fill_diagonal_(0)
    total = chemins.sum().item()
    fermes = (chemins * Rf).sum().item()      # ... et x~z aussi
    # fermeture transitive : composantes connexes (union-find)
    parent = list(range(len(ids)))

    def racine(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b in R.nonzero().tolist():
        parent[racine(a)] = racine(b)
    classes = {}
    for a in range(len(ids)):
        classes.setdefault(racine(a), []).append(a)
    gr = sorted((c for c in classes.values() if len(c) > 1), key=len, reverse=True)
    taux = 100 * fermes / total if total else float("nan")
    print(f"   seuil {seuil} : {fr(R.sum().item() / 2, 0)} paires voisines ; quand x~y et y~z, on a x~z dans {fr(taux)} % des cas ; "
          f"après fermeture : {len(gr)} classes de 2 mots ou plus, la plus grosse a {len(gr[0]) if gr else 0} mots")
    bilan.append({"seuil": seuil, "paires": int(R.sum().item() / 2), "transitif_pct": taux, "classes": len(gr),
                  "plus_grosse": len(gr[0]) if gr else 0,
                  "exemples": [[tok.decode([ids[a]]).strip() for a in c] for c in gr if 3 <= len(c) <= 6][:8]})
    if seuil == 0.5:
        # le contre-exemple le plus net : x~y et y~z bien voisins, mais x et z éloignés
        meilleur = None
        for y in (Rf.sum(1) >= 2).nonzero().flatten().tolist():
            vs = R[y].nonzero().flatten().tolist()
            for x, z in itertools.combinations(vs, 2):
                if not R[x, z]:
                    note = min(S[x, y], S[y, z]).item() - S[x, z].item()
                    if meilleur is None or note > meilleur[0]:
                        meilleur = (note, x, y, z)
        if meilleur:
            _, x, y, z = meilleur
            m = lambda a: tok.decode([ids[a]]).strip()
            print(f"      contre-exemple : {m(x)} ~ {m(y)} ({S[x, y]:.2f}) et {m(y)} ~ {m(z)} ({S[y, z]:.2f}), mais {m(x)} et {m(z)} : {S[x, z]:.2f}")
            bilan[-1]["contre_exemple"] = [m(x), m(y), m(z), S[x, y].item(), S[y, z].item(), S[x, z].item()]
        for c in bilan[-1]["exemples"]:
            print("      classe :", ", ".join(c))
print("Conclusion : la ressemblance n'est pas transitive. Les « classes » n'existent qu'après fermeture transitive,")
print("et si le seuil est trop bas elles fusionnent en une seule classe géante.")
enregistrer("06_equivalence", {"voisins": voisins, "mots": len(ids), "bilan": bilan})
