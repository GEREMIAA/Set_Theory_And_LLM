#!/usr/bin/env python3
"""9. L'ENSEMBLE DE RÉPONSES : un modèle qui sait dire « je ne sais pas ».

Au lieu de rendre UNE réponse, le modèle rend un ENSEMBLE de réponses : {B}, ou {A, C},
ou {A, B, C, D} quand il ne sait pas. On règle la taille de l'ensemble pour que la bonne
réponse soit dedans 9 fois sur 10 (méthode : « prédiction conforme »).

  1. 600 questions à 4 choix fabriquées par le programme (on connaît donc la bonne réponse).
  2. Pour chaque question, UNE passe dans le modèle : on lit la probabilité des lettres A, B, C, D.
  3. On coupe les questions en deux moitiés au hasard : la première sert à régler le seuil,
     la seconde à vérifier. On recommence 500 fois avec d'autres coupes.

  python 09_ensemble_de_reponses.py            (les probabilités sont gardées : relancer ne refait que l'analyse)
"""
import json
import math
import os
import random

from commun import MODELE, RESULTATS, enregistrer, fr

LETTRES = "ABCD"
CACHE = os.path.join(RESULTATS, "09_probabilites.json")
CAPITALES = {
    "la France": "Paris", "l'Espagne": "Madrid", "l'Italie": "Rome", "l'Allemagne": "Berlin",
    "le Portugal": "Lisbonne", "la Belgique": "Bruxelles", "les Pays-Bas": "Amsterdam", "la Suisse": "Berne",
    "l'Autriche": "Vienne", "la Pologne": "Varsovie", "la Grèce": "Athènes", "la Suède": "Stockholm",
    "la Norvège": "Oslo", "la Finlande": "Helsinki", "le Danemark": "Copenhague", "l'Irlande": "Dublin",
    "la Hongrie": "Budapest", "la Roumanie": "Bucarest", "la Bulgarie": "Sofia", "la Croatie": "Zagreb",
    "la Serbie": "Belgrade", "l'Ukraine": "Kiev", "la Russie": "Moscou", "la Turquie": "Ankara",
    "l'Égypte": "Le Caire", "le Maroc": "Rabat", "l'Algérie": "Alger", "la Tunisie": "Tunis",
    "le Sénégal": "Dakar", "le Mali": "Bamako", "le Nigeria": "Abuja", "le Kenya": "Nairobi",
    "l'Éthiopie": "Addis-Abeba", "le Ghana": "Accra", "l'Afrique du Sud": "Pretoria", "Madagascar": "Antananarivo",
    "le Canada": "Ottawa", "les États-Unis": "Washington", "le Mexique": "Mexico", "Cuba": "La Havane",
    "le Brésil": "Brasilia", "l'Argentine": "Buenos Aires", "le Chili": "Santiago", "le Pérou": "Lima",
    "la Colombie": "Bogota", "le Venezuela": "Caracas", "l'Uruguay": "Montevideo", "la Bolivie": "Sucre",
    "la Chine": "Pékin", "le Japon": "Tokyo", "la Corée du Sud": "Séoul", "l'Inde": "New Delhi",
    "le Pakistan": "Islamabad", "le Bangladesh": "Dacca", "la Thaïlande": "Bangkok", "le Vietnam": "Hanoï",
    "l'Indonésie": "Jakarta", "les Philippines": "Manille", "la Malaisie": "Kuala Lumpur", "le Népal": "Katmandou",
    "l'Iran": "Téhéran", "l'Irak": "Bagdad", "l'Arabie saoudite": "Riyad", "Israël": "Jérusalem",
    "le Liban": "Beyrouth", "la Jordanie": "Amman", "l'Australie": "Canberra", "la Nouvelle-Zélande": "Wellington",
    "le Kazakhstan": "Astana", "la Mongolie": "Oulan-Bator", "l'Islande": "Reykjavik", "la Tchéquie": "Prague",
    "la Slovaquie": "Bratislava", "la Lituanie": "Vilnius", "la Géorgie": "Tbilissi",
}


def questions():
    """600 questions, toujours les mêmes (graine fixe). La bonne lettre est tirée au hasard."""
    rnd, Q = random.Random(2026), []

    def poser(famille, texte, bonne, fausses):
        choix = [bonne] + fausses
        rnd.shuffle(choix)
        Q.append({"famille": famille, "texte": texte, "choix": [str(c) for c in choix], "bonne": choix.index(bonne)})

    def proches(v, ecarts):
        faux = set()
        while len(faux) < 3:
            f = v + rnd.choice(ecarts)
            if f > 0 and f != v:
                faux.add(f)
        return sorted(faux)

    for _ in range(150):
        a, b = rnd.randint(10, 99), rnd.randint(10, 99)
        poser("addition", f"Combien font {a} + {b} ?", a + b, proches(a + b, [-20, -11, -10, -2, -1, 1, 2, 10, 11, 20]))
    for _ in range(150):                      # les fausses réponses finissent par le même chiffre : il faut vraiment calculer
        a, b = rnd.randint(12, 99), rnd.randint(12, 99)
        poser("multiplication", f"Combien font {a} × {b} ?", a * b, proches(a * b, [-200, -100, -30, -20, -10, 10, 20, 30, 100, 200]))
    pays = list(CAPITALES)
    for p in pays + pays:
        autres = rnd.sample([c for c in CAPITALES.values() if c != CAPITALES[p]], 3)
        de = "du " + p[3:] if p.startswith("le ") else "des " + p[4:] if p.startswith("les ") else "de " + p
        poser("capitale", f"Quelle est la capitale {de} ?", CAPITALES[p], autres)
    for _ in range(150):
        n = set()
        while len(n) < 4:
            x = round(rnd.choice([rnd.random(), rnd.random() / 10, rnd.randint(1, 9) / 10]), rnd.choice([1, 2, 3]))
            if x > 0:
                n.add(x)
        ecrit = lambda x: str(x).replace(".", ",")
        poser("plus grand nombre", "Quel est le plus grand de ces nombres ?", ecrit(max(n)), [ecrit(x) for x in n if x != max(n)])
    return Q


def probabilites(Q):
    """Une passe par question : probabilité que le modèle donne à chaque lettre (ramenée à somme 1)."""
    if os.path.exists(CACHE):
        c = json.load(open(CACHE))
        if c["modele"] == MODELE and c["questions"] == [q["texte"] + "|".join(q["choix"]) for q in Q]:
            return c["p"]
    import torch
    from commun import jetons, modele
    tok, mod = jetons(), modele()
    ids = [tok(l)["input_ids"] for l in LETTRES]
    assert all(len(i) == 1 for i in ids)
    ids = [i[0] for i in ids]
    P = []
    for k, q in enumerate(Q, 1):
        texte = q["texte"] + "\n" + "\n".join(f"{l}) {c}" for l, c in zip(LETTRES, q["choix"])) + "\nRéponds par une seule lettre."
        t = tok.apply_chat_template([{"role": "user", "content": texte}], tokenize=False, add_generation_prompt=True)
        with torch.no_grad():
            fin = mod(**tok(t, return_tensors="pt")).logits[0, -1].double()
        tout = torch.softmax(fin, -1)[ids]
        P.append({"p": (tout / tout.sum()).tolist(), "masse_lettres": tout.sum().item()})
        if k % 100 == 0:
            print(f"   {k}/{len(Q)} questions lues", flush=True)
    os.makedirs(RESULTATS, exist_ok=True)
    json.dump({"modele": MODELE, "questions": [q["texte"] + "|".join(q["choix"]) for q in Q], "p": P}, open(CACHE, "w"))
    return P


def seuil(scores, alpha):
    """Le réglage : on trie les « surprises » (1 - probabilité de la bonne réponse) de la moitié
    de réglage et on prend celle de rang ceil((n+1)(1-alpha)). C'est tout."""
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha))
    return 1.0 if k > n else sorted(scores)[k - 1]


def ensemble(p, q):
    """L'ensemble de réponses : toutes les lettres dont la surprise ne dépasse pas le seuil."""
    return [i for i in range(4) if 1 - p[i] <= q]


def essai(Q, P, alpha, graine):
    idx = list(range(len(Q)))
    random.Random(graine).shuffle(idx)
    regl, verif = idx[:len(idx) // 2], idx[len(idx) // 2:]
    q = seuil([1 - P[i]["p"][Q[i]["bonne"]] for i in regl], alpha)
    return q, [(i, ensemble(P[i]["p"], q)) for i in verif]


def main():
    Q = questions()
    print(f"{len(Q)} questions à 4 choix ; modèle {MODELE}")
    P = probabilites(Q)
    familles = sorted({q["famille"] for q in Q})
    juste = lambda i: max(range(4), key=lambda c: P[i]["p"][c]) == Q[i]["bonne"]
    print("\nLa réponse seule (la lettre la plus probable) :")
    seule = {}
    for f in ["toutes"] + familles:
        I = [i for i, q in enumerate(Q) if f in ("toutes", q["famille"])]
        seule[f] = sum(juste(i) for i in I) / len(I)
        print(f"   {f:18s} {len(I):4d} questions   juste {fr(100 * seule[f])} %   (hasard : 25 %)")
    print(f"   lettres choisies : " + ", ".join(f"{l} {sum(max(range(4), key=lambda c: P[i]['p'][c]) == k for i in range(len(Q)))}" for k, l in enumerate(LETTRES))
          + f" ; bonnes réponses : " + ", ".join(f"{l} {sum(q['bonne'] == k for q in Q)}" for k, l in enumerate(LETTRES)))

    # --- la recette naïve : empiler les lettres les plus probables jusqu'à 90 % de probabilité
    def naif(p, niveau=0.9):
        E, s = [], 0.0
        for c in sorted(range(4), key=lambda c: -p[c]):
            E.append(c)
            s += p[c]
            if s >= niveau:
                break
        return E
    N = [naif(P[i]["p"]) for i in range(len(Q))]
    naive = {"contient_la_bonne": sum(Q[i]["bonne"] in N[i] for i in range(len(Q))) / len(Q),
             "taille_moyenne": sum(map(len, N)) / len(Q)}
    print(f"\nRecette naïve (croire les probabilités du modèle, empiler jusqu'à 90 %) :")
    print(f"   la bonne réponse est dans l'ensemble {fr(100 * naive['contient_la_bonne'])} % du temps (promis : 90 %), taille moyenne {fr(naive['taille_moyenne'], 2)}")

    # --- la prédiction conforme, 500 coupes au hasard
    print("\nPrédiction conforme (seuil réglé sur une moitié, vérifié sur l'autre, 500 coupes) :")
    tableau = {}
    for alpha in (0.20, 0.10, 0.05):
        couv, taille, seuls, seuls_justes, parfam = [], [], [], [], {f: [] for f in familles}
        for g in range(500):
            _, E = essai(Q, P, alpha, g)
            couv.append(sum(Q[i]["bonne"] in e for i, e in E) / len(E))
            taille.append(sum(len(e) for _, e in E) / len(E))
            un = [(i, e) for i, e in E if len(e) == 1]
            seuls.append(len(un) / len(E))
            if un:
                seuls_justes.append(sum(Q[i]["bonne"] == e[0] for i, e in un) / len(un))
            for f in familles:
                F = [(i, e) for i, e in E if Q[i]["famille"] == f]
                parfam[f].append((sum(Q[i]["bonne"] in e for i, e in F) / len(F), sum(len(e) for _, e in F) / len(F)))
        couv.sort()
        moy = lambda L: sum(L) / len(L)
        tableau[alpha] = {"promis": 1 - alpha, "contient_la_bonne": moy(couv), "de": couv[25], "a": couv[474],
                          "taille_moyenne": moy(taille), "part_ensembles_a_1": moy(seuls),
                          "justesse_des_ensembles_a_1": moy(seuls_justes) if seuls_justes else None,
                          "par_famille": {f: {"contient_la_bonne": moy([x[0] for x in v]), "taille_moyenne": moy([x[1] for x in v])}
                                          for f, v in parfam.items()}}
        t = tableau[alpha]
        print(f"   promis {fr(100 * (1 - alpha), 0)} % : obtenu {fr(100 * t['contient_la_bonne'])} % (9 coupes sur 10 entre {fr(100 * t['de'])} et {fr(100 * t['a'])}), "
              f"taille moyenne {fr(t['taille_moyenne'], 2)}, ensembles à 1 seule réponse : {fr(100 * t['part_ensembles_a_1'])} %"
              + (f", justes à {fr(100 * t['justesse_des_ensembles_a_1'])} %" if seuls_justes else ""))
    print("\nPar famille, pour 90 % promis (la promesse vaut pour l'ENSEMBLE des questions, pas pour chaque famille) :")
    for f, v in tableau[0.10]["par_famille"].items():
        print(f"   {f:18s} bonne réponse dedans {fr(100 * v['contient_la_bonne'])} %   taille moyenne {fr(v['taille_moyenne'], 2)}   (réponse seule : {fr(100 * seule[f])} %)")

    # --- une coupe en détail : la taille de l'ensemble dit-elle le doute ?
    q, E = essai(Q, P, 0.10, 0)
    print(f"\nUne coupe en détail (seuil {fr(q, 3)}) : la taille de l'ensemble mesure le doute")
    detail = {}
    for k in range(0, 5):
        K = [(i, e) for i, e in E if len(e) == k]
        if K:
            detail[k] = {"questions": len(K), "reponse_seule_juste": sum(juste(i) for i, _ in K) / len(K),
                         "contient_la_bonne": sum(Q[i]["bonne"] in e for i, e in K) / len(K)}
            print(f"   ensembles de taille {k} : {len(K):3d} questions ; la réponse seule y est juste à {fr(100 * detail[k]['reponse_seule_juste'])} %"
                  f" ; la bonne est dans l'ensemble à {fr(100 * detail[k]['contient_la_bonne'])} %")
    exemples = []
    for k in (1, 2, 4):
        for i, e in E:
            if len(e) == k:
                exemples.append({"question": Q[i]["texte"], "choix": Q[i]["choix"], "bonne": Q[i]["choix"][Q[i]["bonne"]],
                                 "ensemble": [Q[i]["choix"][c] for c in e], "probabilites": [round(x, 3) for x in P[i]["p"]]})
                print(f"   exemple : {Q[i]['texte']} {Q[i]['choix']} -> ensemble {{{', '.join(Q[i]['choix'][c] for c in e)}}} (bonne : {Q[i]['choix'][Q[i]['bonne']]})")
                break
    enregistrer("09_ensemble_de_reponses", {
        "questions": len(Q), "familles": {f: sum(q["famille"] == f for q in Q) for f in familles},
        "reponse_seule_juste": seule, "masse_moyenne_sur_les_4_lettres": sum(p["masse_lettres"] for p in P) / len(P),
        "recette_naive_90": naive, "prediction_conforme": {str(a): t for a, t in tableau.items()},
        "une_coupe": {"seuil": q, "par_taille": detail, "exemples": exemples}})


if __name__ == "__main__":
    main()
