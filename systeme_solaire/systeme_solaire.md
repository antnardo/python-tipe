# Module `systeme_solaire.py`

Mouvement des planètes et de sondes spatiales, sous leur attraction mutuelle. Les
positions de départ viennent des éléments orbitaux du JPL [1], valables de 1800 à
2050. Tout est en unités SI, dans le repère de l'écliptique.

Un ensemble de corps, c'est trois tableaux : `gm` (les produits $`G m`$), `r` (une
ligne par corps, trois colonnes) et `v`. Une sonde a une masse nulle : elle subit
l'attraction sans l'exercer.

Exemples complets : [`planetes.md`](planetes.md), [`sonde_mars.md`](sonde_mars.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from systeme_solaire import JOUR, UA, date, systeme, verlet

noms = ["Mercure", "Vénus", "Terre", "Mars"]
gm, r, v = systeme(noms, date(2027, 1, 1))
t, positions, vitesses = verlet(gm, r, v, duree=700 * JOUR, pas=JOUR / 2)
print("tableau des positions :", positions.shape)

fig, axe = plt.subplots(figsize=(5, 5), layout="constrained")
axe.plot(0, 0, "o", color="orange")
for i, nom in enumerate(noms, start=1):
    x, y, _ = (positions[:, i] - positions[:, 0]).T / UA
    (courbe,) = axe.plot(x, y, linewidth=0.8, label=nom)
    axe.plot(x[0], y[0], "o", color=courbe.get_color())
axe.set(xlabel="x (ua)", ylabel="y (ua)", aspect="equal")
axe.legend(loc="upper right", fontsize="small")
plt.show()
```

```text
tableau des positions : (1401, 5, 3)
```

![Orbites des quatre planètes proches du Soleil](figures/systeme_solaire_module.png "Les points marquent les positions au 1er janvier 2027")

## Conditions initiales

### `date`

`date(annee, mois, jour)` : temps écoulé (s) depuis le 1ᵉʳ janvier 2000 à midi,
l'origine des éléments orbitaux. La date demandée est prise à 0 h.

- `annee`, `mois`, `jour` : trois entiers.

### `position_vitesse`

`position_vitesse(planete, t)` : position (m) et vitesse (m/s) par rapport au
Soleil.

- `planete` : un nom parmi `ELEMENTS`, avec ses accents ; `"Terre"` est le centre
  de masse de la Terre et de la Lune ;
- `t` : date (s), donnée par `date`.

### `systeme`

`systeme(planetes, t)` : renvoie `gm`, `r`, `v` pour le Soleil (indice 0) et les
planètes, dans l'ordre demandé. Le repère est celui du centre de masse.

- `planetes` : liste de noms ;
- `t` : date (s).

### `ajouter_sonde`

`ajouter_sonde(gm, r, v, position, vitesse)` : renvoie les trois tableaux, avec
un corps de masse nulle en plus, à la fin.

- `gm`, `r`, `v` : un ensemble de corps ;
- `position`, `vitesse` : celles de la sonde (m, m/s), dans le même repère.

```python
from systeme_solaire import ajouter_sonde, position_vitesse

for nom in ["Terre", "Mars", "Jupiter"]:
    r0, v0 = position_vitesse(nom, date(2027, 1, 1))
    distance, vitesse = np.linalg.norm(r0) / UA, np.linalg.norm(v0) / 1e3
    print(f"{nom:<8} {distance:.3f} ua  {vitesse:.2f} km/s")

terre = r[3], v[3]
gm2, r2, v2 = ajouter_sonde(gm, r, v, terre[0] * 1.02, terre[1])
print(len(gm), "corps, puis", len(gm2))
```

```text
Terre    0.983 ua  30.29 km/s
Mars     1.647 ua  22.26 km/s
Jupiter  5.334 ua  12.74 km/s
5 corps, puis 6
```

### `kepler`

`kepler(anomalie_moyenne, e)` : résout l'équation de Kepler $`E - e \sin E = M`$ par
la méthode de Newton. Renvoie l'anomalie excentrique (rad).

- `anomalie_moyenne` : $`M`$ (rad), proportionnelle au temps ; ramenée entre
  $`-\pi`$ et $`\pi`$ ;
- `e` : excentricité, inférieure à 1.

### `rotation_z`

`rotation_z(angle)` : matrice de rotation autour de l'axe $`z`$.

- `angle` : angle (rad).

### `rotation_x`

`rotation_x(angle)` : matrice de rotation autour de l'axe $`x`$. Avec la précédente,
elle passe du plan de l'orbite à l'écliptique.

- `angle` : angle (rad).

```python
from systeme_solaire import kepler, rotation_x, rotation_z

anomalie = kepler(1.0, 0.2)
print(f"E = {anomalie:.6f}, E - e sin(E) = {anomalie - 0.2 * np.sin(anomalie):.6f}")
print((rotation_z(np.pi / 2) @ [1, 0, 0]).round(3), end=" ")
print((rotation_x(np.pi / 2) @ [0, 1, 0]).round(3))
```

```text
E = 1.185324, E - e sin(E) = 1.000000
[0. 1. 0.] [0. 0. 1.]
```

## Dynamique

### `acceleration`

`acceleration(gm, r)` : accélération de chaque corps (m/s²), somme des attractions
de tous les autres.

- `gm` : produits $`G m`$ (m³/s²) ;
- `r` : positions (m), une ligne par corps.

```python
from systeme_solaire import acceleration

normes = np.linalg.norm(acceleration(gm, r), axis=1)
for nom, norme in zip(["Soleil", *noms], normes, strict=True):
    print(f"{nom:<8} {1e3 * norme:.4f} mm/s²")
```

```text
Soleil   0.0000 mm/s²
Mercure  28.2022 mm/s²
Vénus    11.4865 mm/s²
Terre    6.1329 mm/s²
Mars     2.1871 mm/s²
```

### `verlet`

`verlet(gm, r, v, duree, pas, tous_les=1)` : intègre à pas fixe [2, 3]. Renvoie les
instants, les positions et les vitesses ; les positions sont rangées par instant,
corps, coordonnée. L'énergie oscille sans dériver : c'est la méthode à prendre
pour suivre des planètes longtemps.

- `gm`, `r`, `v` : un ensemble de corps ;
- `duree` : durée (s) ;
- `pas` : pas de temps (s) ; un centième de la plus courte période est un bon
  départ, à vérifier en le divisant par 2 ;
- `tous_les` : on garde un instant sur `tous_les`, pour économiser la mémoire.

### `adaptatif`

`adaptatif(gm, r, v, instants, rtol=1e-10)` : intègre par Runge-Kutta d'ordre 8 à
pas adaptatif. Renvoie positions et vitesses, rangées de même. À prendre pour une
sonde qui passe près d'une planète, où le pas doit devenir très petit.

- `gm`, `r`, `v` : un ensemble de corps ;
- `instants` : instants voulus (s), croissants ; le premier est celui de l'état
  de départ ;
- `rtol` : erreur relative tolérée à chaque pas.

```python
from systeme_solaire import adaptatif

instants = np.linspace(0, 700 * JOUR, 11)
precis, _ = adaptatif(gm, r, v, instants)
ecart = np.linalg.norm(positions[-1] - precis[-1], axis=1) / 1e3
for nom, distance in zip(["Soleil", *noms], ecart, strict=True):
    print(f"{nom:<8} écart entre les deux méthodes : {distance:8.1f} km")
```

```text
Soleil   écart entre les deux méthodes :      0.3 km
Mercure  écart entre les deux méthodes : 1260090.0 km
Vénus    écart entre les deux méthodes : 132723.8 km
Terre    écart entre les deux méthodes :  48809.9 km
Mars     écart entre les deux méthodes :   9214.7 km
```

Mercure, la plus rapide, est la moins bien suivie par un pas fixe : l'écart atteint
2 % de sa distance au Soleil. Avec un pas deux fois plus petit, il serait divisé
par 4.

## Grandeurs conservées

### `energie`

`energie(gm, r, v)` : énergie mécanique totale, multipliée par $`G`$ (unités SI).
Seule sa variation relative sert.

- `gm`, `r`, `v` : un ensemble de corps, à un seul instant.

### `moment_cinetique`

`moment_cinetique(gm, r, v)` : moment cinétique total, un vecteur, multiplié par
$`G`$.

- `gm`, `r`, `v` : comme pour `energie`.

```python
from systeme_solaire import energie, moment_cinetique

debut, fin = energie(gm, r, v), energie(gm, positions[-1], vitesses[-1])
print(f"variation relative de l'énergie : {abs(fin / debut - 1):.0e}")
debut = moment_cinetique(gm, r, v)
fin = moment_cinetique(gm, positions[-1], vitesses[-1])
ecart = np.linalg.norm(fin - debut) / np.linalg.norm(debut)
print(f"variation relative du moment cinétique : {ecart:.0e}")
```

```text
variation relative de l'énergie : 3e-07
variation relative du moment cinétique : 3e-15
```

## Constantes

| Nom | Contenu |
| --- | --- |
| `UA` | unité astronomique (m) |
| `JOUR`, `SIECLE` | jour et siècle julien (s) |
| `GM_SOLEIL` | $`G m`$ du Soleil (m³/s²) |
| `GM` | $`G m`$ de chaque planète, satellites compris (m³/s²) |
| `ELEMENTS` | éléments orbitaux de chaque planète, et leur variation par siècle |

## Preuves

Ce que contrôle `systeme_solaire_preuves.py` :

- **Fermeture** : une orbite elliptique se referme, avec un écart divisé par 4
  quand le pas est divisé par 2.
- **Énergie** : Verlet la garde pendant 100 tours ; la méthode d'Euler la change
  d'un quart en 5 tours.
- **Huit planètes** : énergie et moment cinétique pendant un siècle.

```python
import runpy

runpy.run_module("systeme_solaire_preuves", run_name="__main__")
```

```text
Orbite d'excentricité 0,2 : écart de fermeture après un tour (ua)
  200, 400, 800 pas : 4.3e-03, 1.1e-03, 2.7e-04
  pas moitié : écart divisé par 4.0 (ordre 2)
Variation relative de l'énergie
  Verlet, 100 tours, 200 pas par tour   2.6e-04
  Euler, 5 tours, 1000 pas par tour     2.5e-01
  adaptatif, 100 tours, rtol = 1e-03    2.0e-02
  adaptatif, 100 tours, rtol = 1e-06    4.9e-04
  adaptatif, 100 tours, rtol = 1e-10    2.0e-08
Huit planètes pendant un siècle, pas d'un jour
  énergie 3e-06, moment cinétique 5e-15
```

La comparaison aux positions publiées par le JPL est dans [`planetes.md`](planetes.md).

## Bibliographie

1. E. M. Standish, J. G. Williams, « Approximate positions of the planets », JPL,
   [ssd.jpl.nasa.gov](https://ssd.jpl.nasa.gov/planets/approx_pos.html), table 1.
   Produits $`G m`$ : [paramètres astrodynamiques](https://ssd.jpl.nasa.gov/astro_par.html).
2. L. Verlet, *Physical Review* 159, 98-103 (1967),
   [10.1103/PhysRev.159.98](https://doi.org/10.1103/PhysRev.159.98).
3. W. C. Swope et al., *Journal of Chemical Physics* 76, 637-649 (1982),
   [10.1063/1.442716](https://doi.org/10.1063/1.442716).
