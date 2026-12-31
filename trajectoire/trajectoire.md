# Module `trajectoire.py`

Mouvement d'un point soumis à des forces quelconques. On résout
$`\vec r\,'' = \vec a(t, \vec r, \vec r\,')`$, à deux ou trois dimensions, en
mètres, secondes et kilogrammes.

Une force est une fonction `force(t, r, v)` qui renvoie un vecteur, en newtons.
Les forces forment une liste : pour en ajouter une, on écrit une fonction.

Exemples complets : [`ballon.md`](ballon.md), [`pendule.md`](pendule.md), [`manege.md`](manege.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from trajectoire import acceleration, arret, poids, simuler, trainee


def altitude(t, r, v):
    return r[2]


m = 0.43  # ballon de football (kg)
forces = [poids(m), trainee(rho=1.2, surface=0.038, cd=0.25)]
depart, vitesse = [0, 0, 0], [20, 0, 15]
sol = arret(altitude, sens=-1)
avec = simuler(acceleration(forces, m), depart, vitesse, 10, [sol])
sans = simuler(acceleration(forces[:1], m), depart, vitesse, 10, [sol])
print(f"portée : {avec.r[0, -1]:.1f} m, et {sans.r[0, -1]:.1f} m dans le vide")

fig, axe = plt.subplots(figsize=(7, 3), layout="constrained")
axe.plot(avec.r[0], avec.r[2], label="avec traînée")
axe.plot(sans.r[0], sans.r[2], "--", label="dans le vide")
axe.set(xlabel="x (m)", ylabel="z (m)")
axe.legend()
plt.show()
```

```text
portée : 39.7 m, et 61.2 m dans le vide
```

![Trajectoire d'un ballon avec et sans traînée](figures/trajectoire_module.png "La traînée raccourcit la portée et redresse la chute")

## Résultat

### `Trajectoire`

Ce que renvoie `simuler`. C'est un tuple : `t, r, v, evenements = trajectoire`
fonctionne aussi.

- `t` : instants (s), un tableau de `points` valeurs ;
- `r` : positions (m), une ligne par coordonnée : `r[0]` est $`x`$ à tous les
  instants, `r[:, -1]` la position finale ;
- `v` : vitesses (m/s), rangées de même ;
- `t_evenements` : une liste, avec pour chaque événement le tableau de ses
  instants (s).

## Forces

Chaque fonction reçoit les constantes et **renvoie une fonction**
`force(t, r, v)`.

### `poids`

`poids(m, g=9.81)` : poids d'une masse, le troisième axe étant vertical vers le
haut. Demande donc trois coordonnées.

- `m` : masse (kg) ;
- `g` : pesanteur (m/s²).

### `trainee`

`trainee(rho, surface, cd)` : traînée à grand nombre de Reynolds,
$`-\frac{1}{2} \rho S C_d \, v \, \vec v`$.

- `rho` : masse volumique du fluide (kg/m³) ;
- `surface` : maître-couple, la surface vue de face (m²) ;
- `cd` : coefficient de traînée, supposé constant.

### `magnus`

`magnus(rho, rayon, omega, cn)` : force de Magnus sur une boule en rotation,
$`2 \pi \rho C_n R^3 \, \vec \omega \wedge \vec v`$.

- `rho` : masse volumique du fluide (kg/m³) ;
- `rayon` : rayon de la boule (m) ;
- `omega` : vecteur rotation (rad/s), trois composantes, constant ;
- `cn` : coefficient sans dimension, à mesurer ou à lire dans un article.

### `lorentz`

`lorentz(q, champ_e, champ_b)` : force de Lorentz
$`q (\vec E + \vec v \wedge \vec B)`$, dans des champs uniformes.

- `q` : charge (C) ;
- `champ_e` : champ électrique (V/m), trois composantes ;
- `champ_b` : champ magnétique (T), trois composantes.

```python
from trajectoire import lorentz, magnus

r, v = np.zeros(3), np.array([20.0, 0, 0])
print("poids     ", poids(m)(0, r, v))
print("traînée   ", trainee(1.2, 0.038, 0.25)(0, r, v))
print("Magnus    ", magnus(1.2, 0.11, [0, 0, 50], 0.1)(0, r, v).round(3))
print("Lorentz   ", lorentz(2.0, [1, 0, 0], [0, 0, 0.5])(0, r, v))
```

```text
poids      [ 0.      0.     -4.2183]
traînée    [-2.28 -0.   -0.  ]
Magnus     [0.    1.004 0.   ]
Lorentz    [  2. -20.   0.]
```

### Écrire sa propre force

Un ressort, un vent, une force qui dépend du temps : la signature
`force(t, r, v)` suffit.

```python
def ressort(t, r, v):
    return -5.0 * r  # raideur de 5 N/m


oscillation = simuler(acceleration([ressort], 0.2), [0.1, 0], [0, 0], 2)
periode = 2 * np.pi * np.sqrt(0.2 / 5)
retour = np.interp(periode, oscillation.t, oscillation.r[0])
print(f"après une période, {periode:.3f} s : x = {retour:.4f} m")
```

```text
après une période, 1.257 s : x = 0.1000 m
```

## Résolution

### `acceleration`

`acceleration(forces, m)` : la fonction $`\vec a(t, \vec r, \vec v)`$, somme des
forces divisée par la masse.

- `forces` : liste de fonctions `force(t, r, v)` (N) ;
- `m` : masse (kg).

### `simuler`

`simuler(a, r0, v0, duree, evenements=(), rtol=1e-09, atol=1e-09, points=1000)` :
intègre le mouvement depuis $`t = 0`$ et renvoie une `Trajectoire`. Lève
`RuntimeError` si le calcul échoue.

- `a` : fonction `a(t, r, v)` (m/s²), par exemple celle de `acceleration` ;
- `r0`, `v0` : position (m) et vitesse (m/s) de départ, de même taille ;
- `duree` : durée maximale (s) ; un événement d'arrêt peut l'écourter ;
- `evenements` : liste faite avec `passage` et `arret` ;
- `rtol` : erreur relative tolérée à chaque pas ;
- `atol` : erreur absolue tolérée, dans l'unité de `r` et de `v` ; à réduire
  pour un problème microscopique ;
- `points` : nombre d'instants renvoyés, sans effet sur la précision.

L'algorithme est Runge-Kutta d'ordre 5(4), à pas adaptatif [1], de SciPy [2].

## Événements

### `passage`

`passage(grandeur, sens=0)` : note les instants où une grandeur s'annule, sans
arrêter le calcul.

- `grandeur` : fonction `grandeur(t, r, v)` qui renvoie un nombre ;
- `sens` : `-1` en décroissant seulement, `+1` en croissant, `0` pour les deux.

### `arret`

`arret(grandeur, sens=0)` : même chose, mais le calcul s'arrête au premier
passage.

- `grandeur`, `sens` : comme pour `passage`.

```python
from trajectoire import passage


def vitesse_verticale(t, r, v):
    return v[2]


tir = simuler(
    acceleration(forces, m),
    depart,
    vitesse,
    10,
    [passage(vitesse_verticale, sens=-1), sol],
)
sommet, chute = tir.t_evenements
print(f"sommet à {sommet[0]:.2f} s, sol à {chute[0]:.2f} s")
print(f"dernier instant : {tir.t[-1]:.2f} s, altitude {abs(tir.r[2, -1]):.0e} m")
```

```text
sommet à 1.28 s, sol à 2.69 s
dernier instant : 2.69 s, altitude 1e-15 m
```

Au départ, l'altitude est nulle elle aussi. Avec `sens=-1`, seul le retour au sol
arrête le calcul.

## Exploitation

### `travail`

`travail(force, trajectoire)` : travail d'une force le long du mouvement (J),
par la méthode de Simpson sur les points de la trajectoire.

- `force` : fonction `force(t, r, v)` (N) ;
- `trajectoire` : ce que renvoie `simuler`.

```python
from trajectoire import travail


def cinetique(tir, i):
    return m * np.sum(tir.v[:, i] ** 2) / 2


somme = sum(travail(force, tir) for force in forces)
print(f"travail de la traînée  {travail(forces[1], tir):8.3f} J")
print(f"somme                  {somme:8.3f} J")
print(f"énergie cinétique      {cinetique(tir, -1) - cinetique(tir, 0):8.3f} J")
```

```text
travail de la traînée   -76.672 J
somme                   -76.672 J
énergie cinétique       -76.672 J
```

Le travail du poids est nul, car le ballon revient à son altitude de départ. Le
travail total est égal à la variation d'énergie cinétique : c'est une vérification
à refaire avec ses propres forces.

## Preuves

`trajectoire_preuves.py` compare des calculs à des solutions connues.

- **Portée dans le vide** : $`v^2 \sin(2\alpha)/g`$.
- **Chute avec traînée** : $`\frac{V^2}{g} \ln \cosh \frac{g t}{V}`$, où $`V`$ est la
  vitesse limite.
- **Spirale** : angle dont tourne une balle sans pesanteur, soumise à la traînée
  et à la force de Magnus [3].
- **Bilan d'énergie** : la variation d'énergie est le travail de la traînée.
- **Énergie dans B** : un champ magnétique ne la change pas, même après 100 tours.

```python
import runpy

runpy.run_module("trajectoire_preuves", run_name="__main__")
```

```text
Preuve                               attendu        obtenu   écart relatif
Portée dans le vide (m)          90.34933514   90.34933514         8.9e-16
Chute avec traînée (m)           77.20286538   77.20286539         1.6e-10
Spirale : angle final (rad)       0.60895025    0.60895025         3.1e-10
Bilan d'énergie (J)            -130.89033847 -130.89033847         1.6e-11
Énergie dans B, 100 tours         1.00000000    0.99999933         6.7e-07

Effet de la tolérance (1e-3 est la valeur par défaut de solve_ivp)
rtol          écart, chute        écart, B
1e-03              9.3e-04         1.4e-02
1e-06              3.1e-07         2.0e-04
1e-09              1.6e-10         6.7e-07

Méthode d'Euler sur la chute : l'écart suit le pas (ordre 1)
pas = 0.1     écart relatif = 6.8e-03
pas = 0.05    écart relatif = 3.4e-03
pas = 0.025   écart relatif = 1.7e-03
```

## Bibliographie

1. J. R. Dormand, P. J. Prince, « A family of embedded Runge-Kutta formulae »,
   *Journal of Computational and Applied Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X(80)90013-3).
2. P. Virtanen et al., « SciPy 1.0 », *Nature Methods* 17, 261-272 (2020),
   [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2).
3. G. Dupeux et al., voir la bibliographie de [`ballon.md`](ballon.md).
