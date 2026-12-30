# Doublet de charges

On trace les lignes de champ de deux charges opposées, et l'on mesure à quelle
distance elles se comportent comme un dipôle. Le script est `doublet.py`, les
fonctions sont dans `champs.py`.

## Le problème

Deux charges $`q`$ et $`-q`$, de 1 nC, sont écartées de $`a`$ = 2 cm. Le champ est la
somme de ceux des deux charges :

```math
\vec E = \sum_i \frac{q_i}{4\pi\varepsilon_0} \frac{\vec r - \vec r_i}{|\vec r - \vec r_i|^3}
```

De loin, on le remplace par le champ d'un dipôle, plus simple. Mais que veut
dire « de loin » : 2 $`a`$, 10 $`a`$, 100 $`a`$ ?

## L'algorithme

Le champ se calcule directement, charge par charge.

Une ligne de champ est tangente au champ en chaque point. En la parcourant à
vitesse constante, on obtient une équation différentielle, que `solve_ivp`
intègre [1] :

```math
\frac{\mathrm{d}\vec r}{\mathrm{d}s} = \frac{\vec E}{|\vec E|}
```

où $`s`$ est la longueur parcourue. Diviser par la norme évite des pas minuscules
près des charges, où le champ est très grand.

## Le code

```python
def direction(s, point):
    vecteur = champ(point)
    return np.sign(longueur) * vecteur / np.linalg.norm(vecteur)
```

La fonction `ligne` accepte n'importe quel champ, électrique ou magnétique.
L'argument `arret` interrompt la ligne à l'approche de la charge négative, où le
champ diverge.

Les lignes partent d'un petit cercle autour de la charge positive, à angles
réguliers.

## Le résultat

![Lignes de champ et équipotentielles d'un doublet, et écart au dipôle](figures/doublet.png "À gauche, le champ ; à droite, l'erreur de l'approximation")

Les lignes de champ coupent les équipotentielles à angle droit.

| Distance | Plus grand écart relatif au dipôle |
| --- | --- |
| $`a`$ | 44 % |
| 2 $`a`$ | 12 % |
| 5 $`a`$ | 2,0 % |
| 10 $`a`$ | 0,5 % |
| 50 $`a`$ | 0,02 % |

L'écart décroît comme $`(a/r)^2`$ : c'est ce que prévoit le terme suivant du
développement. « De loin » veut donc dire 10 $`a`$ si l'on accepte 0,5 % d'erreur.
La réponse dépend de la précision voulue.

## Les preuves

- **Théorème de Gauss** : le flux à travers une sphère vaut $`q/\varepsilon_0`$ à
  10⁻⁶ près si la charge est dedans, et 2·10⁻¹⁵ fois cette valeur si elle est
  dehors.
- **Lignes de champ** : celles d'un fil parcouru par un courant doivent être des
  cercles. Le rayon calculé est constant à 9·10⁻⁷ près sur un tour.
- **Dipôle** : la pente −2 vérifie à la fois le champ exact et la formule du
  dipôle. Une erreur dans l'un des deux donnerait un écart constant.

## Les limites

- **La densité des lignes ne mesure pas le champ** sur une figure plane : les
  lignes s'écartent aussi hors du plan.
- Les charges sont **données**. Dans un conducteur, elles se répartissent
  d'elles-mêmes, et il faut résoudre l'équation de Laplace : c'est le dossier
  `laplace`.
- Près d'une charge, le champ diverge.

## À adapter

- D'autres charges : allonger les listes `charges` et `positions`.
- Une distribution continue, comme un disque ou un fil : la découper en petites
  charges, et vérifier que le résultat ne change plus quand on en prend deux
  fois plus.
- Une particule dans ce champ : donner `electrique` comme force à `simuler`, du
  dossier `trajectoire`.

## Bibliographie

1. J. R. Dormand, P. J. Prince, « A family of embedded Runge-Kutta formulae »,
   *Journal of Computational and Applied Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X%2880%2990013-3).
   L'algorithme qui suit les lignes.
2. D. J. Griffiths, *Introduction to Electrodynamics*, 4ᵉ éd., Cambridge
   University Press, 2017,
   [10.1017/9781108333511](https://doi.org/10.1017/9781108333511). Le
   développement multipolaire.
