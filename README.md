<p align="center"><img src="affiche_ensembles_llm.png" width="620" alt="Les ensembles du langage : au centre, l'attention d'un modèle de langage dessinée comme un ensemble de couples (i, j) avec j ≤ i, en or les mots que voit « froid » ; autour, l'anneau des 32 parties d'un ensemble de 5 mots ; dans les huit maisons, huit idées de la théorie des ensembles"></p>

# Les ensembles du langage : la théorie des ensembles dans un LLM

Un grand modèle de langage (LLM) comme Qwen, Llama ou Claude a l'air d'une machine mystérieuse. Pourtant, beaucoup de ses pièces sont des objets que les mathématiciens connaissent depuis plus d'un siècle : des **ensembles**, des **fonctions**, des **relations** et des **infinis**. Ce dépôt les montre, une idée à la fois, sans formules compliquées.

Le dépôt contient :
- **l'affiche** ci-dessus ;
- **huit petits programmes**, un par idée de l'affiche, qui mesurent chaque idée sur un vrai modèle : voir la notice [Huit idées, vues dans un vrai modèle](notice_huit_idees.md) ;
- **un cas concret utile** : un modèle qui sait dire « je ne sais pas », en rendant un *ensemble* de réponses au lieu d'une seule : voir la notice [L'ensemble de réponses](notice_ensemble_de_reponses.md).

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

**Honnêteté :** sur l'affiche, le seul chiffre mesuré est la taille du vocabulaire de Qwen 2.5. Les petits graphiques sont des **schémas** pour illustrer les idées, pas des mesures. Les vraies mesures sont dans les notices ; elles nuancent l'affiche sur deux points : la phrase de 16 mots fait 17 jetons, et les mots voisins ne forment de vraies classes qu'après avoir forcé la transitivité.

## Les mesures, en bref

Tout tourne sur le processeur d'un PC ordinaire, avec le petit modèle libre Qwen2.5-0.5B (1 Go).

| | Idée | Ce qu'on a mesuré |
|---|---|---|
| 1 | L'ensemble | 151 665 jetons, aucun doublon |
| 2 | Les suites | dès 16 jetons, plus de textes possibles que d'atomes dans l'univers |
| 3 | La fonction | même texte → mêmes probabilités, dont la somme vaut 1 |
| 4 | Le cardinal | chaque texte reçoit un numéro, et on retrouve le texte à partir du numéro |
| 5 | La diagonale | dès 2 jetons de contexte, plus de fonctions possibles que de modèles de cette taille |
| 6 | L'équivalence | « se ressembler » n'est transitif que dans 69 % des cas : ce n'est pas une vraie équivalence |
| 7 | L'ordre | le regard vers le futur vaut exactement 0 ; changer la fin ne change rien au début |
| 8 | Russell | **pas de conclusion** : le petit modèle répond « faux » à presque tout |
| 9 | L'ensemble de réponses | promis « la bonne réponse est dedans 9 fois sur 10 » : obtenu 89,9 % |

Chaque notice dit aussi ce que la mesure **ne prouve pas**.

## Refaire les mesures

```bash
pip install torch transformers
cd programmes
python 01_ensemble.py        # puis 02 … 09 ; les résultats vont dans resultats/
```

Le modèle (1 Go) se télécharge tout seul au premier lancement. Aucune carte graphique n'est nécessaire.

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
