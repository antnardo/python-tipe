# Module `rayons.py`

Tracé exact de rayons lumineux **dans un plan** : à travers des surfaces, ou dans
un milieu d'indice variable. Un rayon est un point $`\vec p`$ et une direction
unitaire $`\vec u`$ : ni angle, ni signe à choisir, ni approximation des petits
angles. Pour calculer l'image d'une scène en trois dimensions, voir [`rayons3d.md`](rayons3d.md).

Exemples complets : [`lentille.md`](lentille.md), [`mirage.md`](mirage.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from rayons import Surface, rencontre_axe, tracer

# Lentille biconvexe, puis miroir plan
verre = 1.5
montage = [
    Surface(0, 0.10, verre, 0.03),
    Surface(0.01, -0.10, 1.0, 0.03),
    Surface(0.06, np.inf, None, 0.03),
]
fig, axe = plt.subplots(figsize=(7, 4), layout="constrained")
for h in np.linspace(-0.025, 0.025, 9):
    points, u = tracer([-0.04, h], [1, 0], montage)
    points.append(points[-1] + 0.045 * u)
    axe.plot(*(100 * np.array(points).T), "tab:red", linewidth=0.8)
for sommet, rayon in [(0, 0.10), (0.01, -0.10), (0.06, np.inf)]:
    y = np.linspace(-0.03, 0.03, 50)
    x = sommet + (0 if np.isinf(rayon) else y**2 / (2 * rayon))
    axe.plot(100 * (x + 0 * y), 100 * y, "tab:blue")
axe.set(xlabel="x (cm)", ylabel="y (cm)", ylim=(-3.2, 3.2))
plt.show()

points, u = tracer([-0.04, 1e-4], [1, 0], montage[:2])
print(f"foyer image de la lentille : x = {100 * rencontre_axe(points[-1], u):.2f} cm")
```

```text
foyer image de la lentille : x = 10.83 cm
```

![Rayons à travers une lentille, renvoyés par un miroir](figures/rayons_module.png "Un montage est une liste de surfaces, dans l'ordre où la lumière les rencontre")

## Surfaces

### `Surface`

Dioptre ou miroir, plan ou sphérique, centré sur l'axe $`(Ox)`$.

- `sommet` : abscisse où la surface coupe l'axe (m) ;
- `rayon` : rayon de courbure **algébrique** (m) ; le centre est en
  `sommet + rayon` ; `np.inf` pour un plan ;
- `indice` : indice du milieu qui suit, ou `None` pour un miroir ;
- `demi_hauteur` : au-delà, le rayon est arrêté (m) ; sans limite par défaut.

| Surface, lumière venant de gauche | `rayon` |
| --- | --- |
| face d'entrée bombée vers la source | positif |
| face de sortie bombée vers l'image | négatif |
| miroir concave | négatif |

### `intersection`

`intersection(p, u, surface)` : point d'impact et normale unitaire, ou `None` si le
rayon manque la surface.

- `p`, `u` : point et direction unitaire du rayon ;
- `surface` : une `Surface`.

### `tracer`

`tracer(p, u, surfaces, indice=1.0)` : suit un rayon à travers des surfaces [1].
Renvoie la liste des points de passage, départ compris, et la direction finale.
Celle-ci vaut `None` si le rayon s'est perdu : surface manquée ou réflexion
totale.

- `p` : point de départ (m) ;
- `u` : direction, de norme quelconque ;
- `surfaces` : liste de `Surface`, **dans l'ordre où la lumière les rencontre** ;
- `indice` : indice du milieu de départ.

Après un miroir, la lumière repart vers la gauche, et `tracer` ne connaît que les
surfaces de la liste : sur la figure, on arrête les rayons avant la lentille. Pour traverser de nouveau une
lentille, on la remet dans la liste, surfaces dans l'ordre inverse, avec les
indices qui conviennent.

### `rencontre_axe`

`rencontre_axe(p, u)` : abscisse (m) où un rayon coupe l'axe.

- `p`, `u` : point et direction, par exemple le dernier point et la direction que
  renvoie `tracer`. Le rayon ne doit pas être parallèle à l'axe.

```python
from rayons import intersection

point, normale = intersection(np.array([-1, 0.02]), np.array([1.0, 0]), montage[0])
print("impact :", point.round(5), " normale :", normale.round(3))
print("trop haut :", intersection(np.array([-1, 0.05]), np.array([1.0, 0]), montage[0]))
```

```text
impact : [0.00202 0.02   ]  normale : [-0.98  0.2 ]
trop haut : None
```

## Lois de Snell-Descartes

### `refracter`

`refracter(u, normale, n1, n2)` : direction réfractée, ou `None` en cas de
réflexion totale.

- `u` : direction unitaire du rayon incident ;
- `normale` : normale unitaire, dans un sens ou dans l'autre ;
- `n1`, `n2` : indices avant et après la surface.

### `reflechir`

`reflechir(u, normale)` : direction réfléchie.

- `u`, `normale` : comme pour `refracter`.

```python
from rayons import reflechir, refracter

normale = np.array([0.0, 1.0])
for degres in [30, 60]:
    i = np.radians(degres)
    u = np.array([np.sin(i), -np.cos(i)])
    sortie = refracter(u, normale, 1.5, 1.0)
    print(f"du verre vers l'air, à {degres}°")
    print("  réfléchi", reflechir(u, normale).round(3))
    if sortie is None:
        print("  réflexion totale")
    else:
        print(f"  réfracté à {np.degrees(np.arcsin(sortie[0])):.2f}°")
```

```text
du verre vers l'air, à 30°
  réfléchi [0.5   0.866]
  réfracté à 48.59°
du verre vers l'air, à 60°
  réfléchi [0.866 0.5  ]
  réflexion totale
```

## Indice variable

### `rayon_gradient`

`rayon_gradient(indice, p, u, longueur, arrets=(), pas=1e-05, pas_max=np.inf, rtol=1e-09)` :
rayon courbé par un gradient d'indice. On résout
$`\vec r\,'' = \frac{1}{2} \vec{\text{grad}} \, n^2`$ [2] : c'est le mouvement d'un
point de masse 1 dans l'énergie potentielle $`-n^2/2`$. Renvoie les positions et les
vitesses, une ligne par coordonnée, en 500 points.

- `indice` : fonction `indice(x, y)` ;
- `p`, `u` : point de départ (m) et direction, de norme quelconque ;
- `longueur` : durée de ce mouvement, égale à la longueur du rayon divisée par
  $`n`$ (m) ;
- `arrets` : fonctions `f(x, y)` ; le rayon s'arrête quand l'une s'annule ;
- `pas` : écart (m) pour calculer le gradient, petit devant les variations de $`n`$ ;
- `pas_max` : plus grande avance entre deux calculs (m) ; à donner si l'indice ne
  varie que dans une couche mince, que le rayon sauterait sans la voir ;
- `rtol` : erreur relative tolérée.

```python
from rayons import rayon_gradient


def fibre(x, y):
    """Fibre à gradient d'indice : n² = n0² (1 - g² y²)."""
    return 1.5 * np.sqrt(1 - (200 * y) ** 2)


(x, y), v = rayon_gradient(fibre, [0, 0], [1, 0.1], 0.1, pas=1e-7)
print(f"le rayon oscille entre {1e3 * y.min():.3f} et {1e3 * y.max():.3f} mm")
norme = np.hypot(*v) / fibre(x, y)
print(f"norme de la vitesse divisée par n : 1 à {abs(norme - 1).max():.0e} près")
```

```text
le rayon oscille entre -0.498 et 0.498 mm
norme de la vitesse divisée par n : 1 à 2e-09 près
```

## Preuves

Ce que contrôle `rayons_preuves.py` :

- **Snell-Descartes** : 1000 rayons tirés au hasard, réflexion totale comprise.
- **Lentille plan-convexe** : foyer et aberration sphérique, $`-2{,}25 \, h^2`$.
- **Miroir concave** : le foyer a une formule exacte.
- **Gradient parabolique** : le rayon est une sinusoïde.

```python
import runpy

runpy.run_module("rayons_preuves", run_name="__main__")
```

```text
Snell-Descartes, 1000 rayons au hasard : écart 2e-16
Lentille plan-convexe, n = 1,5, R = 1 : foyer attendu 2 - 2,25 h²
  h = 0.01  foyer 1.999775, (foyer - 2) / h² = -2.2501
  h = 0.1   foyer 1.977401, (foyer - 2) / h² = -2.2599
  h = 0.3   foyer 1.788725, (foyer - 2) / h² = -2.3475
Miroir concave, R = 1 : foyer exact, foyer calculé
  h = 0.01  -0.4999749981  -0.4999749981
  h = 0.1   -0.4974810924  -0.4974810924
  h = 0.3   -0.4758575816  -0.4758575816
Gradient d'indice parabolique : écarts relatifs sur y et sur la vitesse
  rtol = 1e-03 : 1e-01, 4e-03
  rtol = 1e-06 : 1e-04, 3e-06
  rtol = 1e-09 : 1e-07, 4e-09
```

## Bibliographie

1. G. H. Spencer, M. V. R. K. Murty, « General ray-tracing procedure », *Journal
   of the Optical Society of America* 52, 672 (1962),
   [10.1364/JOSA.52.000672](https://doi.org/10.1364/JOSA.52.000672).
2. A. Sharma, D. V. Kumar, A. K. Ghatak, « Tracing rays through graded-index
   media: a new method », *Applied Optics* 21, 984-987 (1982),
   [10.1364/AO.21.000984](https://doi.org/10.1364/AO.21.000984).
