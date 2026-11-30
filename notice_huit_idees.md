# Huit idées de la théorie des ensembles, vues dans un vrai modèle de langage

Cette notice reprend les huit maisons de l'affiche. Pour chacune : l'idée en mots simples, ce qu'un petit programme a **vraiment mesuré** sur un modèle, et ce que ça ne prouve pas.

Le modèle utilisé est **Qwen2.5-0.5B**, un petit modèle de langage libre (494 millions de réglages, 1 Go). Il est assez léger pour tourner sur le processeur d'un PC ordinaire, sans carte graphique. Les chiffres ci-dessous viennent des fichiers de `resultats/`, écrits par les programmes de `programmes/`.

| | Idée | Ce qu'on a mesuré |
|---|---|---|
| 1 | L'ensemble | 151 665 jetons, aucun doublon |
| 2 | Les suites | dès 16 jetons, plus de textes possibles que d'atomes dans l'univers |
| 3 | La fonction | même texte → mêmes probabilités, dont la somme vaut 1 |
| 4 | Le cardinal | chaque texte reçoit un numéro, et on retrouve le texte à partir du numéro |
| 5 | La diagonale | dès 2 jetons de contexte, il y a plus de fonctions que de modèles possibles |
| 6 | L'équivalence | « se ressembler » n'est transitif que dans 69 % des cas |
| 7 | L'ordre | regard vers le futur : exactement 0, sur 336 tableaux d'attention |
| 8 | Russell | le petit modèle ne sait pas juger : pas de conclusion |

## 1. L'ensemble : le vocabulaire

**L'idée.** Un ensemble est une collection d'objets tous différents. Un modèle de langage ne lit pas des lettres ni des mots : il lit des **jetons**, des morceaux de mots. La collection de tous ses jetons est son vocabulaire, noté V. C'est un ensemble fini.

**La mesure** (`01_ensemble.py`).
- V contient **151 665 jetons**. Chaque jeton a un seul numéro et chaque numéro un seul jeton : c'est bien un ensemble, sans doublon.
- 48 % des jetons sont faits de lettres latines, 17 % contiennent un caractère chinois (Qwen est un modèle chinois), le reste mélange ponctuation, chiffres, symboles et autres écritures.
- La phrase de l'affiche, « le chat noir dort sur le lit car il fait froid dans la maison ce soir », compte 16 mots mais **17 jetons** : « froid » est coupé en « f » + « roid ». Un mot rare est coupé davantage : « anticonstitutionnellement » devient « ant | icon | stitution | nel | lement ».

**Ce que ça ne dit pas.** Un jeton n'est pas un mot, ni une idée. Le découpage a été choisi par une méthode statistique sur des textes, il ne suit pas la grammaire.

## 2. Les suites : tous les textes possibles

**L'idée.** Un texte est une suite de jetons. L'ensemble de toutes les suites de longueur n se note Vⁿ, et l'ensemble de tous les textes, de toutes les longueurs, se note V\*. Il y a |V|ⁿ textes de n jetons.

**La mesure** (`02_suites.py`).
- 1 jeton : 151 665 textes. 2 jetons : 23 milliards. 3 jetons : 3,5 millions de milliards.
- **Dès 16 jetons**, la longueur d'une phrase, il y a plus de textes possibles (10⁸³) que d'atomes dans l'univers visible (10⁸⁰).
- Qwen 2.5 peut lire 32 768 jetons d'un coup. Le nombre de textes de cette longueur s'écrit avec 169 767 chiffres.

**Ce que ça ne dit pas.** Presque tous ces textes sont du charabia. Les textes qui ont un sens forment une partie minuscule de V\*, et personne ne sait la décrire exactement : c'est justement ce que le modèle apprend à approcher.

## 3. La fonction : ce qu'est le modèle

**L'idée.** Une fonction associe à chaque entrée une sortie, et une seule. Un LLM est une fonction : son entrée est un texte (un élément de V\*), sa sortie est une liste de probabilités, une par jeton, qui dit quel jeton a des chances de venir ensuite. On note f : V\* → Δ(V).

**La mesure** (`03_fonction.py`), sur le texte « Le chat dort sur le ».
- **Même entrée, même sortie** : deux calculs donnent exactement les mêmes nombres.
- Les probabilités sont toutes positives et leur **somme vaut 1** (à 12 chiffres près).
- Le modèle préfère « sol » (6,2 %), « mur » (3,7 %), « bord », « pont », « banc », « lit » (2,1 %). Avec « sur la » à la place de « sur le », il préfère « plage » (7,4 %) : autre entrée, autre image.
- 680 jetons suffisent pour couvrir 90 % de la probabilité, sur 151 665.

**Ce que ça ne dit pas.** Le hasard qu'on voit quand on discute avec un LLM ne vient pas de la fonction : il vient du tirage au sort qu'on fait ensuite dans ses probabilités. Détail technique : la sortie a 151 936 cases, soit 271 de plus que le vocabulaire. Ce sont des cases de réserve, auxquelles le modèle donne une probabilité totale de 0,00004 %.

## 4. Le cardinal : deux tailles d'infini

**L'idée.** Le cardinal d'un ensemble est son nombre d'éléments. Pour les ensembles infinis, Cantor a montré qu'il y a plusieurs tailles. Le plus petit infini, noté ℵ₀, est celui des entiers 0, 1, 2, 3… Un ensemble est **dénombrable** si on peut donner un numéro à chacun de ses éléments. Les nombres réels, eux, sont strictement plus nombreux : leur cardinal est 2^ℵ₀.

**La mesure** (`04_cardinal.py`).
- V\* est infini mais dénombrable, et le programme construit la numérotation : la phrase de l'affiche porte un **numéro de 86 chiffres**, et à partir de ce numéro on retrouve exactement la phrase.
- Dans l'autre sens, chaque entier donne un texte et un seul : le texte n° 1 est « ! », le n° 151 666 est « !! », le n° 1 000 000 000 000 est « KENTIONallet ».
- Dans le modèle, chaque jeton devient un point à 896 coordonnées, un élément de ℝ⁸⁹⁶, espace continu.

**Ce que ça ne dit pas.** Un ordinateur n'a pas de vrais nombres réels. Avec 896 nombres de 32 bits, il n'existe « que » 2^28 672 points possibles : c'est énorme, mais fini. Le continu est le modèle mathématique ; la machine n'en est qu'une approximation. L'affiche écrit ℵ₀ < 2^ℵ₀ : c'est vrai pour les mathématiques, pas pour la mémoire d'un PC.

## 5. La diagonale : il y a toujours plus de fonctions que de modèles

**L'idée.** L'argument diagonal de Cantor : prenez n'importe quelle liste de suites de 0 et de 1. Fabriquez une nouvelle suite en prenant le 1er chiffre de la 1re ligne, le 2e de la 2e ligne, etc., et en les inversant tous. Cette suite diffère de chaque ligne à au moins une place : elle n'est pas dans la liste. Donc aucune liste n'est complète.

**La mesure** (`05_diagonale.py`).
- Sur une liste de 12 suites tirées au hasard, la diagonale inversée n'est pas dans la liste. C'est garanti par construction.
- Le même genre de comptage s'applique au modèle. Qwen2.5-0.5B a **494 032 768 réglages**, écrits sur 7,9 milliards de bits. Il existe donc au plus 2^(7,9 milliards) modèles de cette forme.
- Or le nombre de fonctions « 2 jetons → jeton suivant » est 2^(396 milliards). **Dès 2 jetons de contexte, il y a plus de fonctions que de modèles** : presque aucune n'est atteignable, quel que soit l'entraînement.

**Ce que ça ne dit pas.** Ce n'est pas un défaut du modèle. Les fonctions inatteignables sont presque toutes du pur hasard, sans régularité. Le langage, lui, est plein de régularités, et c'est pour ça qu'un nombre « petit » de réglages peut le capturer. Le comptage du modèle est un argument de tiroirs (ensembles finis) ; la diagonale de Cantor en est la version pour l'infini.

## 6. L'équivalence : les mots qui se ressemblent

**L'idée.** Une relation d'équivalence range les objets en classes. Elle doit être réflexive (x ~ x), symétrique (si x ~ y alors y ~ x) et **transitive** (si x ~ y et y ~ z alors x ~ z). Dans le modèle, chaque jeton est un point ; deux mots proches par le sens sont deux points proches. « Être proche » est-il une équivalence ?

**La mesure** (`06_equivalence.py`).
- Les voisins sont parlants. « trois » a pour voisins « deux », « três », « drei », « quatre », « three ». « Paris » a pour voisins « 巴黎 » (Paris en chinois), « France », « London ».
- Sur 6 000 mots, on décide que x ~ y si leur ressemblance (cosinus) dépasse 0,5. Quand x ~ y et y ~ z, on a x ~ z dans **69,4 % des cas seulement**. La transitivité casse.
- Le contre-exemple le plus net : **your ~ yours** (0,53) et **yours ~ hers** (0,55), mais your et hers ne se ressemblent pas (0,07).
- Si on force la transitivité (on relie de proche en proche), on obtient 1 123 classes, par exemple {know, known, knowledge, knew, knows, knowing} ou {three, four, five, eight, seven, nine}.
- Avec un seuil plus bas (0,3), les classes fusionnent : une seule classe géante avale 5 233 mots sur 6 000.

**Ce que ça ne dit pas.** La ressemblance n'est donc **pas** une relation d'équivalence. L'affiche dit « des mots voisins forment des classes » : c'est vrai seulement après avoir forcé la transitivité, et le résultat dépend du seuil choisi. On a regardé les points d'entrée du modèle, pas ce qu'il calcule ensuite avec le contexte.

## 7. L'ordre : ne lire que le passé

**L'idée.** Une relation d'ordre range les objets : 1 ≤ 2 ≤ 3… Dans un LLM, les jetons sont numérotés par leur place dans le texte, et le mécanisme d'« attention » permet au jeton n° i de regarder le jeton n° j seulement si j ≤ i. Le modèle ne voit jamais le futur. C'est le triangle au centre de l'affiche.

**La mesure** (`07_ordre.py`), sur la phrase de l'affiche (17 jetons).
- Le modèle a 24 couches de 14 « têtes » d'attention, soit 336 tableaux de 17 × 17 nombres. Dans tous, le plus grand poids au-dessus de la diagonale (regarder le futur) vaut **exactement 0**.
- La relation « i voit j » contient 153 couples sur 289, exactement n(n+1)/2.
- On remplace la fin de la phrase (« ce soir » devient « cette nuit »). Pour les 15 premiers jetons, les calculs du modèle ne changent pas d'un cheveu : écart **exactement 0**. À la première place qui voit le changement, l'écart bondit à 11.
- Dans la dernière couche, le mot « froid » regarde surtout « le » (45 %), puis lui-même (16 %) et « sur » (15 %).

**Ce que ça ne dit pas.** Ce triangle n'est pas appris : il est imposé par construction, c'est une règle du montage. Tous les modèles ne l'ont pas (ceux qui servent à classer des textes regardent dans les deux sens). Et « ce qu'un mot regarde » dans une couche n'explique pas à lui seul ce que le modèle comprend.

## 8. Russell : quand une phrase parle d'elle-même

**L'idée.** En 1901, Russell considère l'ensemble R de tous les ensembles qui ne se contiennent pas eux-mêmes. R se contient-il ? Si oui, alors non ; si non, alors oui. La théorie des ensembles de l'époque s'effondrait. Le même piège existe dans le langage : « cette phrase est fausse ».

**La mesure** (`08_russell.py`). On demande au modèle « vrai ou faux ? » et on lit la probabilité qu'il donne à chaque réponse.
- D'abord un contrôle, sur 6 phrases vraies et 6 fausses toutes simples (« Paris est la capitale de la France », « Deux plus deux font cinq »…). Le petit modèle répond « faux » à presque tout : **6 bonnes réponses sur 12**, le niveau du hasard.
- Il reste une faible trace : la phrase vraie reçoit un peu plus de « vrai » que sa jumelle fausse dans 5 paires sur 6.
- Sur les paradoxes, il répond « faux » aussi (probabilité de « vrai » : 2,4 % en moyenne).

**Conclusion honnête : cette expérience ne conclut pas.** Un modèle qui ne sait pas juger « Paris est la capitale de la France » ne nous apprend rien sur les paradoxes. Il faut la refaire avec un modèle plus gros. La seule chose qu'on voit : forcé de choisir entre deux mots, le modèle choisit toujours ; il n'a aucun moyen de répondre « ni l'un ni l'autre ».

Les mathématiciens, eux, s'en sont sortis en changeant les règles : les axiomes modernes (ZFC) interdisent tout simplement de former l'ensemble de Russell.

## Refaire les mesures

Il faut Python 3 avec `torch` et `transformers`. Le modèle (1 Go) se télécharge tout seul au premier lancement.

```bash
cd programmes
python 01_ensemble.py      # puis 02_suites.py, 03_fonction.py, ... 08_russell.py
```

Chaque programme affiche ses résultats et les écrit dans `resultats/`. Aucun n'a besoin de carte graphique ; chacun prend au plus quelques minutes sur un PC ordinaire.

## Ce qui reste à faire

- Refaire l'expérience 8 avec un modèle plus gros, capable de juger des phrases simples.
- Regarder la ressemblance (idée 6) après le passage dans le modèle, avec le contexte, et pas seulement à l'entrée.
- Remplacer les schémas de l'affiche par ces vraies mesures.
