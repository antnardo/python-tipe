# Module `gaz.py`

Gaz de disques durs dans une boîte carrée, à deux dimensions. Entre deux chocs,
chaque disque va tout droit. On calcule donc la date du prochain choc, on y va
d'un coup, on change les vitesses, et l'on recommence [1]. Il n'y a pas de pas de
temps, donc pas d'erreur d'intégration.

Exemples complets : [`maxwell.md`](maxwell.md), [`marche.md`](marche.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from gaz import placer, simuler, vitesses_egales

hasard = np.random.default_rng(0)
nombre, rayon, cote = 100, 0.01, 1.0
r = placer(nombre, cote)
v = vitesses_egales(nombre, 1.0, hasard)
histoire = simuler(r, v, rayon, np.ones(nombre), cote, chocs=3000)
print(f"{len(histoire.t)} états gardés")
normes = np.linalg.norm(histoire.v[-1], axis=1)
print(f"vitesse quadratique moyenne : {np.sqrt(np.mean(normes**2)):.3f} m/s")

fig, axe = plt.subplots(figsize=(5, 5), layout="constrained")
for centre in histoire.r[-1]:
    axe.add_patch(plt.Circle(centre, rayon))
axe.quiver(*histoire.r[-1].T, *histoire.v[-1].T, color="tab:red", width=0.003)
axe.set(xlim=(0, cote), ylim=(0, cote), aspect="equal")
axe.set(xlabel="x (m)", ylabel="y (m)")
plt.show()
```

```text
31 états gardés
vitesse quadratique moyenne : 1.000 m/s
```

![Cent disques et leurs vitesses après 3000 chocs](figures/gaz_module.png "Les vitesses, égales au départ, sont devenues très différentes")

L'énergie se conserve, donc la vitesse quadratique moyenne aussi. Le détail, lui,
change d'un ordinateur à l'autre : chaque choc amplifie les erreurs d'arrondi, et
deux calculs du même gaz finissent par n'avoir plus rien de commun. Seules les
moyennes ont un sens.

## Résultat

### `Histoire`

Ce que renvoie `simuler`.

- `t` : instants gardés (s) ; ils ne sont pas régulièrement espacés ;
- `r` : positions (m), rangées par instant, disque, coordonnée ;
- `v` : vitesses (m/s), rangées de même ;
- `force` : force moyenne sur une paroi (N) ; divisée par le côté, c'est la
  pression à deux dimensions (N/m).

## Départ

### `placer`

`placer(nombre, cote)` : centres des disques, rangés sur une grille, sans contact
si le rayon est inférieur à la moitié de la maille.

- `nombre` : nombre de disques ;
- `cote` : côté de la boîte (m).

### `vitesses_egales`

`vitesses_egales(nombre, vitesse, hasard)` : vitesses de même norme, de directions
tirées au sort. C'est un état très loin de l'équilibre : on voit la distribution
de Maxwell s'établir.

- `nombre` : nombre de disques ;
- `vitesse` : norme commune (m/s) ;
- `hasard` : générateur, `np.random.default_rng(graine)`.

## Simulation

### `simuler`

`simuler(r, v, rayon, masses, cote, chocs, tous_les=100)` : suit le gaz et renvoie
une `Histoire`. Les tableaux de départ ne sont pas modifiés.

- `r`, `v` : positions (m) et vitesses (m/s) de départ, une ligne par disque ;
- `rayon` : rayon des disques (m), le même pour tous ;
- `masses` : tableau des masses (kg) ;
- `cote` : côté de la boîte (m) ;
- `chocs` : nombre total de chocs, avec les parois comme entre disques ;
- `tous_les` : on garde un état tous les `tous_les` chocs.

La durée du calcul croît comme le carré du nombre de disques, pour un même nombre
de chocs.

```python
petits = simuler(r, v, 0.001, np.ones(nombre), cote, chocs=20000, tous_les=1000)
energie = np.sum(v**2) / 2  # masses de 1 kg
print(f"pression x surface : {petits.force * cote:.1f} J")
print(f"énergie cinétique  : {energie:.1f} J")
```

```text
pression x surface : 50.1 J
énergie cinétique  : 50.0 J
```

À deux dimensions, $`P S = N k T`$ est égal à l'énergie cinétique. L'accord est
d'autant meilleur que les disques sont petits et les chocs nombreux.

## Dates des chocs

### `dates_entre_disques`

`dates_entre_disques(r, v, rayon, i, j)` : durée (s) avant le choc de chaque
couple, infinie s'il n'a pas lieu. Il y a choc quand
$`|\Delta \vec r + \Delta \vec v \, t| = 2 R`$, une équation du second degré.

- `r`, `v` : positions et vitesses de tous les disques ;
- `rayon` : rayon des disques (m) ;
- `i`, `j` : deux tableaux d'indices, un couple par position.

### `dates_parois`

`dates_parois(r, v, rayon, cote)` : durée (s) avant que chaque disque touche une
paroi, dans la première colonne pour $`x`$, dans la seconde pour $`y`$.

- `r`, `v`, `rayon`, `cote` : comme pour `simuler`.

### `choc`

`choc(r, v, masses, i, j)` : change les vitesses de deux disques en contact, sans
perte d'énergie. **Modifie `v` sur place** et ne renvoie rien.

- `r`, `v` : positions et vitesses de tous les disques ;
- `masses` : tableau des masses (kg) ;
- `i`, `j` : indices des deux disques.

```python
from gaz import choc, dates_entre_disques, dates_parois

deux_r = np.array([[0.2, 0.5], [0.8, 0.5]])
deux_v = np.array([[1.0, 0.0], [-1.0, 0.0]])
i, j = np.array([0]), np.array([1])
duree = dates_entre_disques(deux_r, deux_v, 0.05, i, j)[0]
print(f"choc entre disques dans {duree:.2f} s")
print("chocs avec les parois :", dates_parois(deux_r, deux_v, 0.05, 1.0).tolist())

deux_r += deux_v * duree
choc(deux_r, deux_v, np.array([1.0, 3.0]), 0, 1)
print("vitesses après le choc :", deux_v.round(3).tolist())
```

```text
choc entre disques dans 0.25 s
chocs avec les parois : [[0.75, inf], [0.75, inf]]
vitesses après le choc : [[-2.0, 0.0], [0.0, 0.0]]
```

## Preuves

Ce que contrôle `gaz_preuves.py` :

- **Un choc** : énergie et quantité de mouvement conservées, sur 1000 tirages.
- **5000 chocs** : l'énergie se conserve et les disques ne se recouvrent jamais.
- **Masses différentes** : à l'équilibre, l'énergie moyenne est la même.
- **Gaz presque parfait** : $`P S = N k T`$.

```python
import runpy

runpy.run_module("gaz_preuves", run_name="__main__")
```

```text
Un choc, 1000 tirages : énergie 2e-15, quantité de mouvement 3e-15
5000 chocs : énergie à 7e-16 près
  plus petite distance entre centres : 1.0000 diamètre
Masses 5 et 1 : rapport des énergies cinétiques moyennes
  au départ 5.00, à l'équilibre 1 à 10 % près (attendu : 1)
Gaz presque parfait : P S / (N k T) = 1.00 (attendu : 1)
```

## Bibliographie

1. B. J. Alder, T. E. Wainwright, « Studies in molecular dynamics. I. General
   method », *Journal of Chemical Physics* 31, 459-466 (1959),
   [10.1063/1.1730376](https://doi.org/10.1063/1.1730376).
