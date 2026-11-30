# Un modèle qui sait dire « je ne sais pas » : l'ensemble de réponses

Programme : `programmes/09_ensemble_de_reponses.py` · résultats : `resultats/09_ensemble_de_reponses.json`
Modèle : Qwen2.5-0.5B (le petit), sur le processeur. Mesures du 30/11/2026.

## L'idée

Un LLM répond toujours, même quand il ne sait pas, et avec le même aplomb. L'idée est de changer la **nature** de la réponse : au lieu d'un élément (« B »), le modèle rend un **ensemble** d'éléments.

- `{B}` : « je sais, c'est B ».
- `{A, C}` : « j'hésite entre A et C ».
- `{A, B, C, D}` : « je ne sais pas ».

Et on règle la taille de ces ensembles pour tenir une promesse : **la bonne réponse est dans l'ensemble 9 fois sur 10**. La méthode s'appelle la *prédiction conforme*.

## La recette (trois lignes)

1. Pour chaque question, on lit en **une seule passe** la probabilité que le modèle donne à chaque lettre A, B, C, D.
2. Sur une moitié des questions (dont on connaît la réponse), on note la « surprise » du modèle : 1 − la probabilité qu'il donnait à la bonne réponse. On trie ces surprises et on prend celle qui en laisse 90 % en dessous : c'est le **seuil**.
3. Pour une nouvelle question, l'ensemble contient **toutes les lettres dont la surprise ne dépasse pas le seuil**.

Aucun réapprentissage, aucune hypothèse sur le modèle : il peut être mauvais ou mal réglé, la promesse tient quand même. Un mauvais modèle donnera simplement de gros ensembles.

## Les questions

600 questions à 4 choix fabriquées par le programme (toujours les mêmes) : 150 additions, 150 multiplications, 150 capitales, 150 « quel est le plus grand nombre ». La bonne lettre est tirée au hasard.

## Ce qu'on a mesuré

**La réponse seule** (la lettre la plus probable) : 42,2 % de justes en tout. Mais c'est très inégal :

| Famille | Réponse seule juste | (hasard : 25 %) |
|---|---|---|
| capitales | 95,3 % | le modèle sait |
| additions | 28,0 % | il ne sait pas |
| multiplications | 24,7 % | il ne sait pas |
| plus grand nombre | 20,7 % | il ne sait pas |

Quand il ne sait pas, il répond quand même, et presque toujours A ou D (A 325 fois, D 169 fois, B et C 53 fois chacune, alors que les bonnes réponses sont bien réparties).

**Les ensembles de réponses** (seuil réglé sur une moitié, vérifié sur l'autre, 500 coupes au hasard) :

| Promis | Obtenu | 9 coupes sur 10 entre | Taille moyenne | Ensembles à 1 réponse | … et justes à |
|---|---|---|---|---|---|
| 80 % | 79,9 % | 74,3 et 85,3 % | 2,34 | 26,4 % | 89,8 % |
| 90 % | 89,9 % | 85,3 et 94,0 % | 2,79 | 21,9 % | 97,0 % |
| 95 % | 95,0 % | 91,7 et 97,7 % | 3,07 | 21,3 % | 97,7 % |

La promesse est tenue, au dixième de pour cent près en moyenne.

**La taille de l'ensemble mesure bien le doute** (une coupe, 300 questions de vérification, 90 % promis) :

| Taille de l'ensemble | Questions | La réponse seule y est juste à |
|---|---|---|
| 1 | 71 | 98,6 % |
| 2 | 28 | 50,0 % |
| 3 | 89 | 27,0 % |
| 4 | 112 | 24,1 % |

Trois exemples réels :
- *Quelle est la capitale de la Malaisie ?* → `{Kuala Lumpur}` (juste).
- *Combien font 81 × 81 ?* → `{6561, 6361}` (la bonne, 6561, est dedans).
- *Quel est le plus grand de ces nombres : 0,1 ; 0,334 ; 0,01 ; 0,3 ?* → les quatre : il ne sait pas.

## À quoi ça sert

Un modèle juste à 42 % est inutilisable tel quel. Avec les ensembles, on sait **sur quelles questions** lui faire confiance : quand il rend une seule réponse (une fois sur cinq), elle est juste à 97 %. Le reste part vers un humain ou vers un modèle plus gros. C'est un tri automatique entre « je sais » et « je ne sais pas ».

## Ce que ça ne prouve pas

- **La promesse vaut en moyenne sur l'ensemble des questions, pas pour chaque famille.** Par famille, pour 90 % promis : capitales 97,3 %, plus grand nombre 93,8 %, multiplications 92,1 %, mais additions **76,4 %**. Pour une promesse par famille, il faut régler un seuil par famille.
- **Elle vaut pour des questions du même genre** que celles du réglage. Changer de sujet demande de régler à nouveau.
- **D'une coupe à l'autre le résultat bouge** : entre 85 et 94 % avec 300 questions de réglage. Plus de questions resserre cet écart.
- **Un ensemble plein ne dit rien d'utile** : le petit modèle rend les quatre choix sur plus d'un tiers des questions. Un meilleur modèle donnera des ensembles plus petits ; c'est à mesurer avec le Qwen 7B.
- **La recette naïve marche aussi ici, par chance** : empiler les lettres jusqu'à 90 % de probabilité contient la bonne réponse 92,5 % du temps, avec des ensembles un peu plus gros (2,95). Mais rien ne le garantit : cela dépend de l'honnêteté des probabilités du modèle. La prédiction conforme, elle, est garantie par un simple comptage.
- **Les questions sont fabriquées**, pas tirées d'un examen réel.
