#!/usr/bin/env python3
"""Dessine l'affiche « Les ensembles du langage » (théorie des ensembles et LLM).

  python affiche/affiche.py            -> affiche/affiche.html (l'affiche, en SVG dans une page)
  puis rendu PNG avec Firefox sans fenêtre :
  firefox --headless --no-remote --profile <dossier vide> --window-size=2400,2800 \
          --screenshot affiche_ensembles_llm.png affiche/affiche.html

Même style que l'affiche « La puce quantique » (dépôt code-quantum).
Les seuls chiffres mesurés : la taille du vocabulaire de Qwen 2.5 (151 643 jetons + 22 spéciaux).
Les autres petits graphiques sont des schémas, pas des mesures.
"""
import math
import os
import random

ICI = os.path.dirname(os.path.abspath(__file__))
W, H = 2400, 2800
CX, CY = 1200, 1230
OR, OR2, BLEU, GRIS_B = "#f1d27a", "#c9a54a", "#7fb0ff", "#4a5a86"
V_QWEN = 151643 + 22   # tokenizer.json de Qwen2.5 : vocabulaire + jetons ajoutés
MOTS = ["le", "chat", "dort", "sur", "lit"]   # l'ensemble E à 5 éléments de l'anneau
PHRASE = "le chat noir dort sur le lit car il fait froid dans la maison ce soir".split()


def polaire(r, a_deg):
    a = math.radians(a_deg - 90)
    return CX + r * math.cos(a), CY + r * math.sin(a)


def esp(n):
    return f"{n:,}".replace(",", " ")


# ------------------------------------------------------------------ centre : l'attention causale
def centre():
    """La relation « i voit j » = {(i, j) : j ≤ i}, un sous-ensemble de N × N (masque causal)."""
    n = len(PHRASE)
    pas = 560 / n
    x0, y0 = CX - pas * (n - 1) / 2, CY - pas * (n - 1) / 2 - 30
    vu = PHRASE.index("froid")  # la ligne en or : ce que voit le mot « froid »
    s = ['<g id="attention">']
    for i in range(n):
        for j in range(n):
            x, y = x0 + j * pas, y0 + i * pas
            if j <= i:
                if i == vu:
                    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{OR}" filter="url(#lueur)"/>')
                else:
                    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#5d6b93"/>')
            else:
                s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#2c3554"/>')
    # la diagonale j = i
    s.append(f'<line x1="{x0 - 12:.1f}" y1="{y0 - 12:.1f}" x2="{x0 + (n - 1) * pas + 12:.1f}" y2="{y0 + (n - 1) * pas + 12:.1f}" '
             f'stroke="{BLEU}" stroke-width="1.4" stroke-dasharray="5 5" opacity=".7"/>')
    for i, m in enumerate(PHRASE):
        col = OR if i == vu else "#9aa3bd"
        s.append(f'<text x="{x0 - 22:.1f}" y="{y0 + i * pas + 6:.1f}" class="mot" text-anchor="end" fill="{col}">{m}</text>')
        s.append(f'<text transform="translate({x0 + i * pas + 5:.1f},{y0 + (n - 1) * pas + 22:.1f}) rotate(50)" '
                 f'class="mot" fill="{OR if i <= vu else "#9aa3bd"}">{m}</text>')
    s.append("</g>")
    return "\n".join(s), PHRASE[vu]


# ------------------------------------------------------------------ anneau : les 32 parties de E
def anneau():
    """P(E) pour |E| = 5 : 2⁵ = 32 parties, une par rayon (ordre de Gray : une seule
    différence d'un rayon au suivant). Point plein = l'élément est dans la partie."""
    s = []
    r0, pas_r = 570, 25
    for k in range(32):
        g = k ^ (k >> 1)
        a = k * 360 / 32
        card = bin(g).count("1")
        x1, y1 = polaire(r0 - 6, a)
        x2, y2 = polaire(r0 + 4 * pas_r + 6, a)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GRIS_B}" stroke-width="1.2" opacity=".6"/>')
        for e in range(5):
            x, y = polaire(r0 + e * pas_r, a)
            if g >> e & 1:
                coul = OR if card in (0, 5) or card == 3 else BLEU
                s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{coul}"/>')
            else:
                s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="#6b7596" stroke-width="1.4"/>')
        xt, yt = polaire(r0 - 26, a)
        s.append(f'<text x="{xt:.1f}" y="{yt + 5:.1f}" class="k">{card}</text>')
    # légende des 5 rangs (les 5 mots), le long du rayon du haut à droite
    for e, m in enumerate(MOTS):
        x, y = polaire(r0 + e * pas_r, 360 / 64)
        s.append(f'<text x="{x + 6:.1f}" y="{y + 4:.1f}" class="k" text-anchor="start" fill="{OR2}" style="font-size:13px">{m}</text>')
    return "\n".join(s)


# ------------------------------------------------------------------ petits graphiques des maisons
WM, HM = 210, 105


def cadre():
    return f'<line x1="0" y1="{HM}" x2="{WM}" y2="{HM}" stroke="{OR2}" stroke-width="1.2" opacity=".6"/>'


def barres(vals, vmax, couleurs, largeur=0.6):
    n = len(vals)
    s = []
    for i, v in enumerate(vals):
        bw = WM / n * largeur
        bx = (i + 0.5) * WM / n - bw / 2
        bh = HM * max(0, min(v, vmax)) / vmax
        s.append(f'<rect x="{bx:.1f}" y="{HM - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" '
                 f'fill="{couleurs[i % len(couleurs)]}"/>')
    return "".join(s)


def maison(i, titre, chiffre, sous, graphe):
    a = i * 45 + 22.5
    x, y = polaire(860, a)
    return "\n".join([f'<g transform="translate({x:.1f},{y:.1f})">',
                      f'<text y="-92" class="maison">{titre}</text>',
                      f'<g transform="translate(-105,-72)">{graphe}</g>',
                      f'<text y="88" class="chiffre">{chiffre}</text>',
                      f'<text y="118" class="sous">{sous}</text>', "</g>"])


def g_ensemble():
    rng = random.Random(3)
    s = [cadre()]
    for r in range(5):
        for c in range(14):
            coul = OR if (r, c) in ((1, 3), (3, 9), (2, 12)) else ("#5d6b93" if rng.random() < .8 else GRIS_B)
            s.append(f'<rect x="{c * 15 + 1}" y="{r * 18 + 14}" width="11" height="11" rx="2" fill="{coul}"/>')
    return "".join(s)


def g_suites():
    # |Vⁿ| = |V|ⁿ en échelle log : des marches régulières
    vals = [n * math.log10(V_QWEN) for n in range(1, 7)]
    return cadre() + barres(vals, vals[-1] * 1.05, [GRIS_B, GRIS_B, GRIS_B, GRIS_B, GRIS_B, OR], 0.6)


def g_fonction():
    p = [0.46, 0.21, 0.12, 0.07, 0.05, 0.04, 0.03, 0.02]
    return cadre() + barres(p, 0.5, [OR] + [BLEU] * 7, 0.65)


def g_cardinal():
    s = [cadre()]
    for k in range(12):   # ℵ₀ : des points séparés
        s.append(f'<circle cx="{10 + k * 9}" cy="40" r="3.2" fill="{BLEU}"/>')
    s.append(f'<text x="126" y="45" class="mini">…</text>')
    s.append(f'<line x1="10" y1="80" x2="200" y2="80" stroke="{OR}" stroke-width="5" stroke-linecap="round"/>')  # le continu
    s.append(f'<text x="200" y="45" class="mini" text-anchor="end">ℵ₀</text>')
    s.append(f'<text x="200" y="70" class="mini" text-anchor="end" fill="{OR}">2<tspan baseline-shift="super" font-size="12">ℵ₀</tspan></text>')
    return "".join(s)


def g_diagonale():
    rng = random.Random(11)
    s = [cadre()]
    n, c = 6, 13
    x0 = (WM - n * c) / 2
    for i in range(n):
        for j in range(n):
            b = rng.randint(0, 1)
            diag = i == j
            s.append(f'<text x="{x0 + j * c + 7:.0f}" y="{i * c + 14}" class="bit" fill="{OR if diag else "#7d87a6"}">{b}</text>')
    # la nouvelle ligne : la diagonale inversée, absente de la liste
    s.append(f'<text x="{x0 - 8:.0f}" y="{n * c + 12}" class="bit" fill="{BLEU}" text-anchor="end">≠</text>')
    rng = random.Random(11)
    bits = [[rng.randint(0, 1) for _ in range(n)] for _ in range(n)]
    for j in range(n):
        s.append(f'<text x="{x0 + j * c + 7:.0f}" y="{n * c + 12}" class="bit" fill="{BLEU}">{1 - bits[j][j]}</text>')
    return "".join(s)


def g_equivalence():
    rng = random.Random(5)
    s = [cadre()]
    for cx, cy, coul in ((40, 52, OR), (105, 38, BLEU), (170, 60, "#b9a7ff")):
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="30" ry="26" fill="none" stroke="{coul}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        for _ in range(6):
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, 17)
            s.append(f'<circle cx="{cx + r * math.cos(a):.1f}" cy="{cy + r * math.sin(a) * .85:.1f}" r="3.4" fill="{coul}"/>')
    return "".join(s)


def g_ordre():
    s = [cadre()]
    n, c = 7, 13
    x0 = (WM - n * c) / 2
    for i in range(n):
        for j in range(n):
            if j <= i:
                s.append(f'<rect x="{x0 + j * c:.0f}" y="{i * c + 6}" width="10" height="10" rx="1.5" fill="{OR if i == n - 1 else "#5d6b93"}"/>')
            else:
                s.append(f'<rect x="{x0 + j * c + 3:.0f}" y="{i * c + 9}" width="4" height="4" fill="#2c3554"/>')
    return "".join(s)


def g_russell():
    s = [cadre()]
    s.append(f'<circle cx="105" cy="52" r="34" fill="none" stroke="{OR}" stroke-width="2"/>')
    s.append(f'<text x="105" y="62" class="chiffre" style="font-size:30px" fill="{OR}">R</text>')
    # flèche qui revient sur elle-même
    s.append(f'<path d="M 139,52 C 185,10 185,94 141,62" fill="none" stroke="{BLEU}" stroke-width="2"/>')
    s.append(f'<path d="M 141,62 l 9,-1 l -5,8 z" fill="{BLEU}"/>')
    s.append(f'<path d="M 71,52 C 25,10 25,94 69,62" fill="none" stroke="{BLEU}" stroke-width="2" stroke-dasharray="4 4"/>')
    return "".join(s)


def maisons():
    return "\n".join([
        maison(0, "L'ENSEMBLE", f"|V| = {esp(V_QWEN)}", "le vocabulaire : les jetons de Qwen 2.5", g_ensemble()),
        maison(1, "LES SUITES", "V* = ⋃ Vⁿ", "tous les textes possibles · |Vⁿ| = |V|ⁿ", g_suites()),
        maison(2, "LA FONCTION", "f : V* → Δ(V)", "un texte ↦ les probabilités du jeton suivant", g_fonction()),
        maison(3, "LE CARDINAL", "ℵ₀ < 2<tspan baseline-shift=\"super\" font-size=\"26\">ℵ₀</tspan>", "textes dénombrables · sens dans ℝᵈ, continus", g_cardinal()),
        maison(4, "LA DIAGONALE", "|P(E)| > |E|", "Cantor : aucune liste ne contient tout", g_diagonale()),
        maison(5, "L'ÉQUIVALENCE", "x ~ y", "des mots voisins forment des classes", g_equivalence()),
        maison(6, "L'ORDRE", "j ≤ i", "attention causale : on ne lit que le passé", g_ordre()),
        maison(7, "RUSSELL", "R ∈ R ⇔ R ∉ R", "l'autoréférence piège aussi le langage", g_russell()),
    ])


# ------------------------------------------------------------------ décor
def ciel():
    rng = random.Random(7)
    s = []
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - CX, y - CY) < 1150 and y < 2350:
            continue
        r = rng.choice([0.8, 1, 1.2, 1.6, 2.2])
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#f5e2a8" opacity="{rng.uniform(.25, .9):.2f}"/>')
    # petites constellations : des ensembles d'étoiles entourés
    for _ in range(14):
        x, y = rng.uniform(60, W - 60), rng.uniform(60, H - 60)
        if math.hypot(x - CX, y - CY) < 1200 and y < 2380:
            continue
        if 2380 < y < 2800 and abs(x - CX) < 950:
            continue
        r = rng.uniform(14, 22)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="none" stroke="{OR2}" stroke-width=".8" stroke-dasharray="3 3" opacity=".6"/>')
        for _ in range(rng.randint(2, 4)):
            a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, r * .6)
            s.append(f'<circle cx="{x + d * math.cos(a):.0f}" cy="{y + d * math.sin(a):.0f}" r="2" fill="{OR}"/>')
    return "\n".join(s)


def graduations():
    s = []
    for i in range(360):
        x1, y1 = polaire(1090, i)
        x2, y2 = polaire(1090 - (14 if i % 10 == 0 else 7), i)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{OR2}" stroke-width="1" opacity=".7"/>')
    for i in range(8):
        x1, y1 = polaire(700, i * 45)
        x2, y2 = polaire(1010, i * 45)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{OR2}" stroke-width="1.6"/>')
    return "\n".join(s)


def affiche():
    c, mot_or = centre()
    haut = f"M {CX - 1050},{CY} A 1050,1050 0 0 1 {CX + 1050},{CY}"
    bas = f"M {CX - 1070},{CY} A 1070,1070 0 0 0 {CX + 1070},{CY}"
    haut_f = f"M {CX - 715},{CY} A 715,715 0 0 1 {CX + 715},{CY}"
    leg = [
        "Au centre, l'attention : l'ensemble des couples (i, j) avec j ≤ i ; en or, les mots que voit « " + mot_or + " ».",
        "L'anneau : les 32 parties de E = {le, chat, dort, sur, lit}, car |P(E)| = 2⁵ ; point plein = le mot est dans la partie.",
        "Les huit maisons : huit idées de la théorie des ensembles qui vivent dans un modèle de langage.",
        "Seul chiffre mesuré : la taille du vocabulaire de Qwen 2.5. Les petits graphiques sont des schémas.",
    ]
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600&family=Lora:ital,wght@0,400;1,400&display=swap">
<style>
html,body{{margin:0;background:#070b1c}}
svg{{display:block}}
.titre-anneau{{font-family:Cinzel,serif;font-size:58px;letter-spacing:8px;fill:{OR}}}
.maison{{font-family:Cinzel,serif;font-size:30px;letter-spacing:4px;fill:{OR};text-anchor:middle}}
.chiffre{{font-family:Lora,serif;font-size:42px;fill:#f6edd2;text-anchor:middle}}
.sous{{font-family:Lora,serif;font-style:italic;font-size:19px;fill:#c9c3ae;text-anchor:middle}}
.k{{font-family:Lora,serif;font-size:15px;fill:#9aa3bd;text-anchor:middle}}
.mot{{font-family:Lora,serif;font-style:italic;font-size:17px}}
.mini{{font-family:Lora,serif;font-size:18px;fill:{BLEU}}}
.bit{{font-family:Lora,serif;font-size:14px;text-anchor:middle}}
.petit{{font-family:Lora,serif;font-style:italic;font-size:24px;fill:{BLEU};letter-spacing:3px}}
.grand-titre{{font-family:Cinzel,serif;font-size:84px;fill:{OR};text-anchor:middle;letter-spacing:4px}}
.legende{{font-family:Lora,serif;font-style:italic;font-size:26px;fill:#d8d2bd;text-anchor:middle}}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
 <radialGradient id="fond" cx="50%" cy="44%" r="70%"><stop offset="0" stop-color="#131a36"/><stop offset="1" stop-color="#060914"/></radialGradient>
 <filter id="lueur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <path id="haut" d="{haut}"/><path id="bas" d="{bas}"/><path id="hautf" d="{haut_f}"/>
</defs>
<rect width="{W}" height="{H}" fill="url(#fond)"/>
{ciel()}
<circle cx="{CX}" cy="{CY}" r="1130" fill="#0a0f24" stroke="{OR}" stroke-width="5" filter="url(#lueur)"/>
<circle cx="{CX}" cy="{CY}" r="1095" fill="none" stroke="{OR2}" stroke-width="1.5"/>
<circle cx="{CX}" cy="{CY}" r="1010" fill="none" stroke="{OR2}" stroke-width="2"/>
<circle cx="{CX}" cy="{CY}" r="700" fill="none" stroke="{OR2}" stroke-width="1.6"/>
<circle cx="{CX}" cy="{CY}" r="535" fill="#0b1128" stroke="{OR2}" stroke-width="1.6"/>
{graduations()}
<text class="titre-anneau"><textPath href="#haut" startOffset="50%" text-anchor="middle">HUIT IDÉES D'ENSEMBLES DANS UN LLM</textPath></text>
<text class="titre-anneau" style="font-size:46px"><textPath href="#bas" startOffset="50%" text-anchor="middle">JETONS · FONCTIONS · INFINIS · NOVEMBRE 2026</textPath></text>
{anneau()}
{maisons()}
{c}
<g font-family="Cinzel,serif" fill="{OR}" text-anchor="middle">
 <text x="{CX}" y="{CY + 440}" font-size="26" letter-spacing="3">EN OR : CE QUE VOIT LE MOT « {mot_or.upper()} »</text>
</g>
<text x="{CX}" y="2500" class="grand-titre">LES ENSEMBLES DU LANGAGE</text>
<line x1="{CX - 620}" y1="2545" x2="{CX - 40}" y2="2545" stroke="{OR2}" stroke-width="2"/>
<line x1="{CX + 40}" y1="2545" x2="{CX + 620}" y2="2545" stroke="{OR2}" stroke-width="2"/>
<path d="M {CX},{2531} l 7,14 l -7,14 l -7,-14 z" fill="{OR}"/>
{"".join(f'<text x="{CX}" y="{2610 + 44 * i}" class="legende">{t}</text>' for i, t in enumerate(leg))}
</svg></body></html>"""


if __name__ == "__main__":
    open(os.path.join(ICI, "affiche.html"), "w").write(affiche())
    print("affiche/affiche.html écrit")
