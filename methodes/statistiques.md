# Lois de probabilité et tirages

`scipy.stats` connaît les lois usuelles et sait en tirer des valeurs. Cette
fiche sert pour les incertitudes et les simulations au hasard.

## Loi normale

Une loi se décrit par un objet, dont les méthodes répondent aux questions
courantes.

```python
import numpy as np
from scipy.stats import norm

loi = norm(loc=10, scale=2)  # moyenne 10, écart-type 2
print(loi.pdf(10), 1 / (2 * np.sqrt(2 * np.pi)))  # densité de probabilité
print(loi.cdf(12).round(4))  # probabilité que x soit inférieur à 12
print((loi.cdf(12) - loi.cdf(8)).round(4))  # à moins d'un écart-type
print((loi.cdf(14) - loi.cdf(6)).round(4))  # à moins de deux
print(loi.ppf(0.95).round(3))  # valeur dépassée dans 5 % des cas
```

```text
0.19947114020071635 0.19947114020071635
0.8413
0.6827
0.9545
13.29
```

| Méthode | Sens |
| --- | --- |
| `pdf(x)` | densité de probabilité, pour une variable continue |
| `pmf(k)` | probabilité de la valeur `k`, pour une variable discrète |
| `cdf(x)` | probabilité d'être inférieur ou égal à `x` |
| `ppf(p)` | l'inverse de `cdf` : le `x` tel que `cdf(x)` vaut `p` |
| `rvs(size=n)` | `n` tirages |

> [!WARNING]
> « À moins d'un écart-type » donne 68 %. La probabilité d'être **inférieur** à la
> moyenne plus un écart-type est de 84 % : on compte alors aussi toutes les
> valeurs très basses.

## Loi uniforme

Quand on ne connaît que les bornes, comme pour une graduation, on prend une loi
uniforme. Pour un intervalle de demi-largeur $`a`$, l'écart-type vaut
$`a/\sqrt{3}`$.

```python
from scipy.stats import uniform

a = 0.5
loi = uniform(loc=-a, scale=2 * a)  # début, puis largeur
print(loi.std(), a / np.sqrt(3))
```

```text
0.28867513459481287 0.2886751345948129
```

## Lois discrètes

```python
from scipy.stats import binom, poisson

piece = binom(n=10, p=0.5)  # 10 lancers
print(piece.pmf(5).round(4), piece.cdf(5).round(4), piece.ppf(0.9))

compteur = poisson(100)  # 100 désintégrations attendues
print(compteur.mean(), compteur.std())
```

```text
0.2461 0.623 7.0
100.0 10.0
```

La loi de Poisson décrit un comptage d'événements indépendants, comme des
désintégrations ou des photons. Son écart-type est la racine de sa moyenne :
**compter $`N`$ événements donne $`N`$ à $`\sqrt{N}`$ près**, soit 10 % pour 100 et 1
% pour 10 000.

## Tirages

```python
hasard = np.random.default_rng(0)
mesures = norm(10, 2).rvs(size=1000, random_state=hasard)
print(mesures.mean().round(3), mesures.std(ddof=1).round(3))
print((mesures.std(ddof=1) / np.sqrt(1000)).round(3))  # incertitude de la moyenne
des = hasard.choice([1, 2, 3, 4, 5, 6], size=10_000, p=[0.1, 0.1, 0.1, 0.1, 0.1, 0.5])
print(np.mean(des == 6))
```

```text
9.904 1.954
0.062
0.4962
```

`choice` tire dans une liste avec des probabilités données ; avec
`replace=False`, un élément ne sort qu'une fois.

## Loi quelconque

Pour tirer selon une densité $`f`$ qui n'est pas dans `scipy`, on inverse sa
fonction de répartition $`F`$ : si $`u`$ est uniforme entre 0 et 1, alors
$`F^{-1}(u)`$ suit la loi $`f`$. L'inversion se fait par interpolation.

```python
import matplotlib.pyplot as plt


def tirer(densite, debut, fin, nombre, hasard, points=2000):
    """Tire selon une densité, normée ou non, nulle hors de [debut, fin]."""
    x = np.linspace(debut, fin, points)
    f = densite(x)
    cumul = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(x))])
    return np.interp(hasard.uniform(0, 1, nombre), cumul / cumul[-1], x)


def vitesse(v):
    """Norme de la vitesse dans un gaz (Maxwell, 3D), en unité de sqrt(kT/m)."""
    return np.sqrt(2 / np.pi) * v**2 * np.exp(-(v**2) / 2)


tirages = tirer(vitesse, 0, 8, 20_000, hasard)
print(tirages.mean().round(3), np.sqrt(8 / np.pi).round(3))  # obtenu, attendu
print(np.mean(tirages**2).round(3), 3)

v = np.linspace(0, 6, 200)
fig, axe = plt.subplots(layout="constrained")
axe.hist(tirages, bins=60, density=True, alpha=0.5, label="20 000 tirages")
axe.plot(v, vitesse(v), "k", label="loi de Maxwell")
axe.set(xlabel=r"$v / \sqrt{kT/m}$", ylabel="densité de probabilité")
axe.legend()
plt.show()
```

```text
1.596 1.596
2.993 3
```

![Tirages selon la loi de Maxwell et sa densité](figures/statistiques_maxwell.png "L'histogramme suit la densité demandée")

## Bibliographie

1. [scipy.stats](https://docs.scipy.org/doc/scipy/tutorial/stats.html),
   documentation officielle de SciPy.
2. BIPM,
   [JCGM 101:2008](https://www.bipm.org/documents/20126/2071204/JCGM_101_2008_E.pdf)
   : les lois à choisir selon ce que l'on sait d'une grandeur, et les tirages.
