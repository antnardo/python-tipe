# Tableaux NumPy

NumPy fournit les tableaux sur lesquels repose presque tout calcul scientifique
en Python. Cette fiche présente ce qui sert dans un TIPE.

## L'essentiel

- créer un tableau : `np.array`, `np.linspace`, `np.zeros` ;
- calculer sur tout le tableau d'un coup, sans boucle ;
- extraire une partie : `v[2:5]`, `m[:, 0]`, `v[v > 0]` ;
- savoir qu'une tranche n'est **pas** une copie.

Le reste se retrouve dans la documentation [1]. Les outils plus avancés, comme
le filtrage, l'interpolation ou l'intégration, sont dans `scipy`.

## Tableaux et listes

```python
import numpy as np

v = np.array([1, 2, 3, 4])
m = np.array([[1, 2], [3, 4], [5, 6]])  # une liste de lignes
print(m)
print(v.shape, m.shape, m.ndim, m.size)
```

```text
[[1 2]
 [3 4]
 [5 6]]
(4,) (3, 2) 2 6
```

`shape` donne la taille dans chaque dimension, `ndim` le nombre de dimensions,
`size` le nombre d'éléments. On n'écrit pas `from numpy import *` : des
centaines de noms arriveraient d'un coup, dont certains remplaceraient les
fonctions de Python.

Deux différences avec une liste :

- **tous les éléments ont le même type** ;
- **la taille est fixée à la création**.

C'est ce qui rend les calculs rapides : les données se suivent en mémoire, et la
boucle s'exécute dans un langage compilé.

## Type des éléments

NumPy choisit le type d'après les données, sauf si on l'impose par `dtype`.

```python
print(np.array([1, 2, 3]).dtype)
print(np.array([1.0, 2, 3]).dtype)
print(np.array([1, 2, 3], dtype=float))
```

```text
int64
float64
[1. 2. 3.]
```

> [!WARNING]
> Un tableau d'entiers reste un tableau d'entiers. Un réel qu'on y range est
> **tronqué sans avertissement**.

```python
entiers = np.array([1, 2, 3])
entiers[0] = 9.99
print(entiers)
```

```text
[9 2 3]
```

## Création

```python
print(np.linspace(0, 1, 5))  # 5 valeurs, les deux bornes comprises
print(np.arange(0, 10, 2))  # de 2 en 2, la dernière borne exclue
print(np.logspace(0, 3, 4))  # de 10^0 à 10^3
print(np.zeros((2, 3)))  # la taille est un n-uplet : deux parenthèses
print(np.full(3, 20.0))
print(np.zeros_like(v))  # même taille et même type que v
```

```text
[0.   0.25 0.5  0.75 1.  ]
[0 2 4 6 8]
[   1.   10.  100. 1000.]
[[0. 0. 0.]
 [0. 0. 0.]]
[20. 20. 20.]
[0 0 0 0]
```

Pour un pas qui n'est pas entier, on préfère `linspace` à `arange` : avec les
arrondis, `arange` peut donner un point de trop.

Pour des nombres au hasard, on crée un générateur. Une graine fixée redonne les
mêmes tirages, ce qui rend un résultat vérifiable :

```python
hasard = np.random.default_rng(0)
print(hasard.uniform(0, 1, 3))
print(hasard.normal(10, 2, 3))  # moyenne 10, écart-type 2
```

```text
[0.63696169 0.26978671 0.04097352]
[10.20980023  8.92866125 10.72319011]
```

## Accès aux éléments

Les indices commencent à 0 ; les indices négatifs partent de la fin. Une tranche
s'écrit `début:fin:pas`, et la fin est exclue.

```python
v = np.arange(10, 16)
print(v)
print(v[0], v[-1], v[1:3], v[::-1])
m = np.arange(12).reshape(3, 4)
print(m)
print(m[1, 2])  # ligne 1, colonne 2
print(m[1])  # toute la ligne 1
print(m[:, 2])  # toute la colonne 2
```

```text
[10 11 12 13 14 15]
10 15 [11 12] [15 14 13 12 11 10]
[[ 0  1  2  3]
 [ 4  5  6  7]
 [ 8  9 10 11]]
6
[4 5 6 7]
[ 2  6 10]
```

On extrait aussi par une liste d'indices, ou par une condition :

```python
x = np.array([3.0, -1.0, 4.0, -1.5, 9.0])
print(x[[0, 2]])
print(x > 0)
print(x[x > 0])
x[x < 0] = 0
print(x)
```

```text
[3. 4.]
[ True False  True False  True]
[3. 4. 9.]
[3. 0. 4. 0. 9.]
```

## Copie et vue

Une tranche est une **vue** : elle partage ses données avec le tableau de
départ. L'affectation `b = a` ne crée pas non plus de nouveau tableau.

```python
a = np.zeros(5)
b = a[1:3]
b[:] = 7
print(a)
c = a.copy()
c[0] = -1
print(a[0], c[0])
```

```text
[0. 7. 7. 0. 0.]
0.0 -1.0
```

C'est une source d'erreurs dans une simulation : pour garder l'état d'un système
à un instant, il faut écrire `etats.append(etat.copy())`.

## Calcul sans boucle

Les opérations se font terme à terme. Les fonctions mathématiques de NumPy
acceptent un tableau entier, celles du module `math` seulement un nombre.

```python
t = np.linspace(0, 1, 5)
print(2 * t + 1)
print(t * t)
print(np.sin(np.pi * t).round(3))
```

```text
[1.  1.5 2.  2.5 3. ]
[0.     0.0625 0.25   0.5625 1.    ]
[0.    0.707 1.    0.707 0.   ]
```

On écrit donc ses propres fonctions avec celles de NumPy, et elles acceptent les
tableaux sans rien de plus. Une condition se traduit par `np.where` :

```python
def signal(t):
    """Vaut 1 pendant la première demi-seconde, puis décroît."""
    return np.where(t < 0.5, 1, np.exp(-(t - 0.5)))


print(signal(t).round(3))
```

```text
[1.    1.    1.    0.779 0.607]
```

Sur dix mille valeurs, `np.cos(t)` est plusieurs dizaines de fois plus rapide
qu'une boucle sur les éléments. La fonction `np.vectorize` rend une fonction
utilisable sur un tableau, mais **ne l'accélère pas** : elle cache la boucle.

## Dimensions différentes

Entre deux tableaux de tailles différentes, NumPy répète celui qui a une
dimension de taille 1. C'est la *diffusion* (*broadcasting*). Elle évite une
double boucle, ici pour une fonction de deux variables :

```python
x = np.linspace(0, 1, 3)
y = np.linspace(0, 2, 5)
f = x[None, :] + 10 * y[:, None]  # une ligne par y, une colonne par x
print(f.shape)
print(f)
```

```text
(5, 3)
[[ 0.   0.5  1. ]
 [ 5.   5.5  6. ]
 [10.  10.5 11. ]
 [15.  15.5 16. ]
 [20.  20.5 21. ]]
```

`None` ajoute une dimension de taille 1. `np.meshgrid(x, y)` donne le même
résultat, avec deux tableaux intermédiaires.

## Sommes et moyennes

```python
m = np.array([[1.0, 2, 3], [4, 5, 9]])
print(m.sum(), m.mean())
print(m.sum(axis=0))  # on somme sur les lignes : un résultat par colonne
print(m.max(axis=1), m.argmax(axis=1))
print(np.std([1, 2, 3, 4]).round(3), np.std([1, 2, 3, 4], ddof=1).round(3))
```

```text
24.0 4.0
[ 5.  7. 12.]
[3. 9.] [2 2]
1.118 1.291
```

> [!WARNING]
> `np.std` divise par $`N`$. L'écart-type **expérimental**, celui d'une série de
> mesures, divise par $`N - 1`$ : il faut écrire `ddof=1`.

Pour dériver ou intégrer des valeurs échantillonnées :

```python
t = np.linspace(0, np.pi, 101)
y = np.sin(t)
derivee = np.gradient(y, t)
print(abs(derivee - np.cos(t))[1:-1].max().round(6))
print(np.sum((y[1:] + y[:-1]) / 2 * np.diff(t)).round(5))  # trapèzes ; exact : 2
```

```text
0.000164
1.99984
```

Dériver des **mesures** amplifie le bruit. Il vaut mieux ajuster un modèle, puis
dériver ce modèle.

## Algèbre linéaire

Le produit de matrices s'écrit `@`. L'opérateur `*` reste un produit terme à
terme.

```python
a = np.array([[2.0, 1], [1, 3]])
b = np.array([3.0, 5])
print(a * a)
print(a @ a)
print(a @ b)
solution = np.linalg.solve(a, b)  # résout a x = b
print(solution, np.allclose(a @ solution, b))
print(np.linalg.eigvalsh(a).round(4))  # valeurs propres d'une matrice symétrique
```

```text
[[4. 1.]
 [1. 9.]]
[[ 5.  5.]
 [ 5. 10.]]
[11. 18.]
[0.8 1.4] True
[1.382 3.618]
```

On compare deux tableaux de réels avec `np.allclose`, jamais avec `==`, à cause
des arrondis. Et l'on n'inverse pas une matrice pour résoudre un système :
`solve` est plus rapide et plus précis.

## Fichiers

```python
tableau = np.column_stack([t[:3], y[:3]])
np.savetxt("mesures.csv", tableau, delimiter=",", header="t,y", fmt="%.6f")
print(open("mesures.csv").read())
relu = np.loadtxt("mesures.csv", delimiter=",")
print(relu.shape)
```

```text
# t,y
0.000000,0.000000
0.031416,0.031411
0.062832,0.062791

(3, 2)
```

`np.save` et `np.load` gardent un tableau dans un format binaire, exact et
rapide à relire. Les fichiers de tableur sont traités dans la fiche
[`fichiers.md`](fichiers.md).

## Bibliographie

1. [NumPy : the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html),
   documentation officielle.
2. C. R. Harris et al., « Array programming with NumPy », *Nature* 585, 357-362
   (2020),
   [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2).
   L'article à citer si l'on cite NumPy.
