<p align="center"><img src="affiche_ensembles_llm.png" width="620" alt="Les ensembles du langage : au centre, l'attention d'un modèle de langage dessinée comme un ensemble de couples (i, j) avec j ≤ i, en or les mots que voit « froid » ; autour, l'anneau des 32 parties d'un ensemble de 5 mots ; dans les huit maisons, huit idées de la théorie des ensembles"></p>

# Les ensembles du langage : la théorie des ensembles dans un LLM

Un grand modèle de langage (LLM) comme Qwen, Llama ou Claude a l'air d'une machine mystérieuse. Pourtant, beaucoup de ses pièces sont des objets que les mathématiciens connaissent depuis plus d'un siècle : des **ensembles**, des **fonctions**, des **relations** et des **infinis**. Ce dépôt les montre, une idée à la fois, sans formules compliquées.

Pour l'instant, il contient l'affiche. D'autres explications et programmes viendront.

## Les huit idées de l'affiche

| | Idée | Dans un LLM |
|---|---|---|
| 🔤 | **L'ensemble** · \|V\| = 151 665 | Le vocabulaire V est un ensemble fini de **jetons** (des morceaux de mots). Celui de Qwen 2.5 en compte 151 665 (151 643 ordinaires et 22 spéciaux). |
| 📜 | **Les suites** · V\* = ⋃ Vⁿ | Un texte est une suite de jetons. L'ensemble de tous les textes possibles, V\*, est la réunion des suites de longueur 1, 2, 3… Il y en a \|V\|ⁿ de longueur n. |
| 🎯 | **La fonction** · f : V\* → Δ(V) | Le modèle est une **fonction** : à chaque texte, il associe une distribution de probabilités sur le jeton suivant. |
| ♾️ | **Le cardinal** · ℵ₀ < 2^ℵ₀ | Les textes sont **dénombrables** (on peut les numéroter), mais les « sens » que le modèle manipule vivent dans ℝᵈ, un espace **continu**, strictement plus grand. |
| ✖️ | **La diagonale** · \|P(E)\| > \|E\| | L'argument de Cantor : aucune liste ne contient toutes les suites de 0 et de 1. Il y a toujours plus de fonctions possibles que de modèles qu'on peut écrire. |
| 🫧 | **L'équivalence** · x ~ y | Des mots voisins par le sens (« chat », « matou ») se regroupent ; les regrouper ainsi revient à former des **classes d'équivalence**. |
| ➡️ | **L'ordre** · j ≤ i | L'attention « causale » : le mot n° i ne regarde que les mots n° j avec j ≤ i, donc seulement le passé. C'est une **relation d'ordre**. |
| 🌀 | **Russell** · R ∈ R ⇔ R ∉ R | « L'ensemble des ensembles qui ne se contiennent pas eux-mêmes » se contient-il ? L'autoréférence piège la théorie des ensembles… et aussi le langage. |

## Lire l'affiche

Elle se lit du centre vers le bord :
- **au centre**, l'attention d'un modèle sur la phrase « le chat noir dort sur le lit car il fait froid dans la maison ce soir ». Chaque point est un couple (i, j) où le mot i voit le mot j. Le triangle montre que chaque mot ne voit que ceux d'avant. En or, ce que voit le mot « froid ».
- **l'anneau** : les 32 parties de l'ensemble E = {le, chat, dort, sur, lit}, puisque \|P(E)\| = 2⁵ = 32. Sur chaque rayon, un point plein veut dire que le mot est dans la partie, un rond vide qu'il n'y est pas. Le petit nombre donne le cardinal de la partie. D'un rayon au suivant, un seul mot change (ordre de Gray).
- **les huit maisons** : les huit idées du tableau ci-dessus, chacune avec un petit schéma.

**Honnêteté :** le seul chiffre mesuré est la taille du vocabulaire de Qwen 2.5, lue dans son fichier `tokenizer.json`. Les petits graphiques sont des **schémas** pour illustrer les idées, pas des mesures.

## Refaire l'affiche

Il faut Python 3 (aucune bibliothèque à installer) et Firefox pour le rendu en image :

```bash
python3 affiche/affiche.py          # écrit affiche/affiche.html (l'affiche en SVG)
firefox --headless --no-remote --profile <dossier vide> --window-size=2400,2800 \
        --screenshot affiche_ensembles_llm.png affiche/affiche.html
```

Avec le Firefox installé par snap (Ubuntu), le dossier de profil doit se trouver dans `~/snap/firefox/common/`.

## Licence

MIT : voir [LICENSE](LICENSE). Projet personnel d'un chercheur indépendant (France), réalisé avec l'aide de Claude (Anthropic).
