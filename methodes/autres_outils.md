# Autres outils

Quelques modules à connaître, avec un exemple chacun. Chaque partie se lit
seule.

## Calcul symbolique avec sympy

`sympy` calcule avec des lettres. Il sert à vérifier un calcul, ou à le faire
quand il est long. Exemple : la formule de Borda, par un développement limité de
la période exacte.

```python
import sympy as sp

theta0, u = sp.symbols("theta_0 u", positive=True)
k = sp.sin(theta0 / 2)
# T / T0 = 2/pi * intégrale de 1/sqrt(1 - k² sin²u), développée pour k petit
petit = sp.symbols("m")
integrande = sp.series(1 / sp.sqrt(1 - petit * sp.sin(u) ** 2), petit, 0, 3).removeO()
rapport = 2 / sp.pi * sp.integrate(integrande, (u, 0, sp.pi / 2))
print(sp.series(rapport.subs(petit, k**2), theta0, 0, 6))
```

```text
1 + theta_0**2/16 + 11*theta_0**4/3072 + O(theta_0**6)
```

`lambdify` transforme une expression en fonction utilisable sur des tableaux :

```python
import numpy as np

x, a = sp.symbols("x a", positive=True)
expression = x**2 * sp.exp(-a * x)
derivee = sp.lambdify((x, a), sp.diff(expression, x))
print(sp.integrate(expression, (x, 0, sp.oo)))
print(derivee(np.array([0.0, 1.0, 2.0]), 1.0).round(4))
```

```text
2/a**3
[0.     0.3679 0.    ]
```

Les fractions s'écrivent `sp.Rational(1, 3)` : `1 / 3` serait un nombre décimal,
donc approché.

## Propriétés des fluides avec CoolProp

`CoolProp` [1] donne les propriétés de plus de cent fluides purs, en unités SI.
On fixe deux grandeurs, et l'on demande une troisième.

```python
from CoolProp.CoolProp import PropsSI

print(
    f"ébullition à 1 atm : {PropsSI('T', 'P', 101325, 'Q', 0, 'Water') - 273.15:.2f} °C"
)
vapeur = PropsSI("H", "T", 373.15, "Q", 1, "Water")
liquide = PropsSI("H", "T", 373.15, "Q", 0, "Water")
print(f"enthalpie de vaporisation : {(vapeur - liquide) / 1e6:.3f} MJ/kg")
```

```text
ébullition à 1 atm : 99.97 °C
enthalpie de vaporisation : 2.256 MJ/kg
```

`Q` est le titre en vapeur : 0 pour le liquide saturé, 1 pour la vapeur saturée.
Voici un réfrigérateur idéal, avec une compression isentropique et une détente
isenthalpique :

```python
fluide, froid, chaud = "R134a", 263.15, 313.15  # -10 °C et 40 °C

h1 = PropsSI("H", "T", froid, "Q", 1, fluide)  # sortie de l'évaporateur
s1 = PropsSI("S", "T", froid, "Q", 1, fluide)
haute = PropsSI("P", "T", chaud, "Q", 0, fluide)
h2 = PropsSI("H", "P", haute, "S", s1, fluide)  # sortie du compresseur
h3 = PropsSI("H", "T", chaud, "Q", 0, fluide)  # sortie du condenseur ; h4 = h3
efficacite = (h1 - h3) / (h2 - h1)
carnot = froid / (chaud - froid)
print(f"efficacité {efficacite:.2f}, limite de Carnot {carnot:.2f}")
```

```text
efficacité 4.03, limite de Carnot 5.26
```

## Accélérer une boucle avec numba

Certaines boucles ne s'écrivent pas avec des tableaux, parce que chaque pas
dépend du précédent. `numba` [2] compile alors la fonction. On ajoute une ligne
:

```py
import numpy as np
from numba import njit


@njit
def marche(pas, graine):
    np.random.seed(graine)
    x, maximum = 0, 0
    for _ in range(pas):
        x += 1 if np.random.random() < 0.5 else -1
        maximum = max(maximum, abs(x))
    return maximum
```

Pour dix millions de pas, cette fonction prend 0,03 s, au lieu de 1 à 2 s sans
`@njit`. Le premier appel est lent, car il compile : on mesure la durée sur le
deuxième. La fonction ne doit contenir que des nombres, des tableaux NumPy et
des boucles.

## Base de données avec sqlite3

Au-delà de quelques dizaines de séries de mesures, retrouver un essai devient
difficile. `sqlite3`, livré avec Python, garde tout dans un seul fichier.

```python
import sqlite3

base = sqlite3.connect("essais.sqlite3")
base.execute("CREATE TABLE IF NOT EXISTS essai (jour TEXT, rayon REAL, vitesse REAL)")
essais = [
    ("2027-01-12", 2.0, 0.31),
    ("2027-01-12", 3.0, 0.68),
    ("2027-01-19", 2.0, 0.33),
]
with base:  # enregistre tout, ou rien en cas d'erreur
    base.executemany("INSERT INTO essai VALUES (?, ?, ?)", essais)
requete = "SELECT rayon, COUNT(*), AVG(vitesse) FROM essai GROUP BY rayon"
for rayon, nombre, vitesse in base.execute(requete):
    print(f"rayon {rayon} mm : {nombre} essai(s), {vitesse:.2f} m/s")
base.close()
```

```text
rayon 2.0 mm : 2 essai(s), 0.32 m/s
rayon 3.0 mm : 1 essai(s), 0.68 m/s
```

Les valeurs passent par des `?`, jamais par une chaîne assemblée à la main.

## Lancer un autre programme

```python
import subprocess
import sys

commande = [sys.executable, "-c", "print(6 * 7)"]
resultat = subprocess.run(commande, capture_output=True, text=True, check=True)
print(resultat.stdout.strip())
```

```text
42
```

La commande est une liste, un élément par argument. `check=True` déclenche une
erreur si le programme échoue ; sans lui, l'échec passe inaperçu.

## Cartes géographiques avec cartopy

`cartopy` trace des données sur un fond de carte. Il télécharge les côtes au
premier usage : il faut donc une connexion.

```py
import cartopy.crs as ccrs
import matplotlib.pyplot as plt

axe = plt.axes(projection=ccrs.LambertConformal(3, 46.5))
axe.set_extent([-5, 10, 41, 52])
axe.coastlines("50m")
axe.gridlines(draw_labels=True, x_inline=False, y_inline=False)
axe.plot(2.35, 48.86, "ro", transform=ccrs.PlateCarree())  # longitude, latitude
plt.show()
```

`transform=ccrs.PlateCarree()` dit que les données sont des longitudes et des
latitudes. Sans lui, les points tombent au mauvais endroit, sans message
d'erreur.

## Programmes spécialisés

Pour un problème que d'autres ont déjà bien résolu, on utilise leur programme,
et l'on passe son temps sur la physique. Il faut alors savoir dire quelle
équation il résout, et le valider sur un cas connu.

| Problème | Programme |
| --- | --- |
| Objectif à plusieurs lentilles | [RayOptics](https://ray-optics.readthedocs.io/) |
| Portance et traînée d'un profil d'aile | [XFOIL](https://web.mit.edu/drela/Public/web/xfoil/) |
| Champs dans une géométrie compliquée, par éléments finis | [FEMM](https://www.femm.info/), [FEniCS](https://fenicsproject.org/) |
| Pointage manuel d'une vidéo | [Tracker](https://opensourcephysics.github.io/tracker-website/) |

## Bibliographie

1. I. H. Bell et al., « Pure and pseudo-pure fluid thermophysical property
   evaluation and the open-source thermophysical property library CoolProp »,
   *Industrial & Engineering Chemistry Research* 53, 2498-2508 (2014),
   [10.1021/ie4033999](https://doi.org/10.1021/ie4033999).
2. S. K. Lam, A. Pitrou, S. Seibert, « Numba : a LLVM-based Python JIT compiler
   », *Proceedings of LLVM-HPC* (2015),
   [10.1145/2833157.2833162](https://doi.org/10.1145/2833157.2833162).
3. A. Meurer et al., « SymPy : symbolic computing in Python », *PeerJ Computer
   Science* 3, e103 (2017),
   [10.7717/peerj-cs.103](https://doi.org/10.7717/peerj-cs.103).
