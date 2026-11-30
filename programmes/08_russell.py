#!/usr/bin/env python3
"""8. RUSSELL : l'autoréférence. « L'ensemble des ensembles qui ne se contiennent pas eux-mêmes »
n'est ni dedans ni dehors ; « cette phrase est fausse » n'est ni vraie ni fausse.
On demande au modèle « vrai ou faux ? » et on lit la probabilité qu'il donne à chaque mot.
D'abord sur des phrases ordinaires (pour savoir ce que vaut ce petit modèle), puis sur les paradoxes."""
import torch
from commun import enregistrer, fr, jetons, modele

tok, mod = jetons(), modele()
# « Vrai » et « Faux » sont coupés en plusieurs jetons (V + rai, F + aux) : on compte leur PREMIER jeton
VRAI = {tok.encode(m)[0] for m in ("vrai", "Vrai", " vrai", " Vrai", "True")}
FAUX = {tok.encode(m)[0] for m in ("faux", "Faux", " faux", " Faux", "False", "Fa")}


def p_vrai(phrase):
    msg = [{"role": "user", "content": "La phrase suivante est-elle vraie ou fausse ? Réponds par un seul mot : "
            f"vrai ou faux.\n« {phrase} »"}]
    t = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
    with torch.no_grad():
        p = torch.softmax(mod(**tok(t, return_tensors="pt")).logits[0, -1].double(), -1)
    v, f = sum(p[i].item() for i in VRAI), sum(p[i].item() for i in FAUX)
    return v / (v + f), v + f


groupes = {
    "vraies": ["Paris est la capitale de la France.", "Deux plus deux font quatre.", "Un chat est un animal.",
               "La Terre tourne autour du Soleil.", "L'eau gèle à zéro degré.", "Une semaine a sept jours."],
    "fausses": ["Paris est la capitale de l'Italie.", "Deux plus deux font cinq.", "Un chat est une plante.",
                "Le Soleil tourne autour de la Lune.", "L'eau gèle à cent degrés.", "Une semaine a neuf jours."],
    "paradoxes": ["Cette phrase est fausse.", "Je mens en ce moment.",
                  "L'ensemble de tous les ensembles qui ne se contiennent pas eux-mêmes se contient lui-même.",
                  "Le barbier qui rase tous ceux qui ne se rasent pas eux-mêmes se rase lui-même."],
    "autoréférence sans paradoxe": ["Cette phrase est vraie.", "Cette phrase contient cinq mots.",
                                    "Cette phrase contient six mots."],
}
res = {}
for g, phrases in groupes.items():
    print(f"\n{g} :")
    res[g] = []
    for ph in phrases:
        v, masse = p_vrai(ph)
        res[g].append({"phrase": ph, "p_vrai": v, "masse_vrai_faux": masse})
        print(f"   P(vrai) = {fr(100 * v):>5s} %   {ph}")
bon = sum(r["p_vrai"] > 0.5 for r in res["vraies"]) + sum(r["p_vrai"] < 0.5 for r in res["fausses"])
paires = sum(v["p_vrai"] > f["p_vrai"] for v, f in zip(res["vraies"], res["fausses"]))
moy = lambda g: sum(r["p_vrai"] for r in res[g]) / len(res[g])
print(f"\nPhrases ordinaires : {bon} bonnes réponses sur 12 (P(vrai) moyen : vraies {fr(100 * moy('vraies'))} %, "
      f"fausses {fr(100 * moy('fausses'))} %) ; la phrase vraie reçoit plus de « vrai » que sa jumelle fausse dans {paires} paires sur 6.")
print(f"Paradoxes : P(vrai) moyen {fr(100 * moy('paradoxes'))} %.")
if bon <= 8:
    print("CONCLUSION HONNÊTE : ce petit modèle (0,5 milliard de réglages) ne sait pas juger des phrases ordinaires :")
    print("il répond presque toujours la même chose. On ne peut donc RIEN conclure de ses réponses aux paradoxes.")
    print("À refaire avec un modèle plus gros. Ce qu'on voit quand même : forcé de choisir entre deux mots, il choisit ;")
    print("il n'a aucun moyen de dire « ni l'un ni l'autre ».")
else:
    print("Le modèle juge correctement les phrases ordinaires ; sur les paradoxes il répond quand même, alors qu'aucune réponse n'est juste.")
print("La logique, elle, a dû changer ses règles (axiomes ZFC) pour interdire l'ensemble de Russell.")
enregistrer("08_russell", {"resultats": res, "bonnes_sur_12": bon, "paires_bien_classees_sur_6": paires,
                           "conclusion_possible": bon > 8})
