# Module `rayons3d.py`

Lancer de rayons en trois dimensions : l'image que voit un observateur. On remonte
la lumière, avec un rayon par pixel [1]. Pour une lentille ou un télescope,
[`rayons.md`](rayons.md), à deux dimensions, suffit.

Tous les rayons sont calculés ensemble : `p` et `u` sont des tableaux de points et
de directions **unitaires**, une ligne par rayon. L'axe $`z`$ est vertical.

Exemple complet : [`boule.md`](boule.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from rayons3d import MIROIR, Plan, Sphere, photographier


def damier(points):
    pairs = (np.floor(points[:, 0]) + np.floor(points[:, 1])) % 2 == 0
    return np.where(pairs[:, None], 0.9, 0.3) * np.ones(3)


def rouge(points):
    return np.full_like(points, [0.8, 0.2, 0.1])


def ciel(u):
    return np.full_like(u, [0.6, 0.75, 0.95])


scene = [
    Plan((0, 0, 0), (0, 0, 1), damier),
    Sphere((-1.3, 0, 0.6), 0.6, rouge),
    Sphere((0, 0, 0.6), 0.6, MIROIR),
    Sphere((1.3, 0, 0.6), 0.6, 1.5),
]
image = photographier(
    oeil=(0, -5, 1.5),
    cible=(0, 0, 0.6),
    champ=0.9,
    taille=(320, 160),
    objets=scene,
    ciel=ciel,
    soleil=(-1, -1, 2),
)
print(image.shape, f"valeurs entre {image.min():.2f} et {image.max():.2f}")

fig, axe = plt.subplots(figsize=(8, 4), layout="constrained")
axe.imshow(image)
axe.set_axis_off()
plt.show()
```

```text
(160, 320, 3) valeurs entre 0.03 et 0.95
```

![Une boule mate, une bille réfléchissante et une boule de verre](figures/rayons3d_module.png "Les trois matières : couleur, miroir, verre")

## Objets

Une scène est une liste d'objets. La **matière** est, au choix :

| Matière | Effet |
| --- | --- |
| un réel, comme `1.5` | verre de cet indice, dans l'air |
| `MIROIR` | réflexion, 90 % de la lumière |
| une fonction `couleur(points)` | surface mate ; renvoie rouge, vert, bleu entre 0 et 1, une ligne par point |

L'indice s'écrit avec un point décimal : `2.0`, et non `2`.

Un rayon réfléchi ou réfracté repart à `DECALAGE` = 10⁻⁶ m de la surface, pour ne
pas la toucher de nouveau. Les objets doivent donc être bien plus grands.

### `Sphere`

- `centre` : trois coordonnées (m) ;
- `rayon` : rayon (m) ;
- `matiere` : voir le tableau ;
- `distance` : méthode `distance(p, u)`, distance au premier point touché, infinie
  si le rayon passe à côté ;
- `normale` : méthode `normale(points)`, normales unitaires vers l'extérieur.

### `Plan`

Plan infini : un sol, un mur.

- `point` : un point du plan (m) ;
- `direction` : normale unitaire, du côté éclairé ;
- `matiere` : `MIROIR` ou une couleur ; pas de verre, un plan n'ayant pas
  d'épaisseur ;
- `distance`, `normale` : les mêmes méthodes que `Sphere`.

Pour une autre forme, on écrit une classe avec `matiere`, `distance` et `normale`.

### `premier_touche`

`premier_touche(p, u, objets)` : distance et numéro du premier objet touché par
chaque rayon. Si aucun ne l'est, la distance est infinie et le numéro n'a pas de
sens.

- `p`, `u` : points et directions ;
- `objets` : la scène.

```python
from rayons3d import premier_touche

p = np.array([[0, -5, 0.6], [0, -5, 0.6], [0, -5, 0.6]])
u = np.array([[0, 1.0, 0], [0, 0, -1.0], [0, 0, 1.0]])
distances, numeros = premier_touche(p, u, scene)
print("distances :", distances, " numéros :", numeros[:2])
```

```text
distances : [4.4 0.6 inf]  numéros : [2 0]
```

## Optique

### `reflechir`

`reflechir(u, normales)` : directions réfléchies.

- `u` : directions incidentes ;
- `normales` : normales unitaires, dans un sens ou dans l'autre.

### `refracter`

`refracter(u, normales, rapport)` : directions réfractées, et part $`R`$ de l'énergie
réfléchie, par les formules de Fresnel pour une lumière non polarisée. En
réflexion totale, $`R`$ vaut 1 et la direction renvoyée n'a pas de sens.

- `u` : directions incidentes ;
- `normales` : normales unitaires, **tournées vers le rayon incident** ;
- `rapport` : $`n_1 / n_2`$, un tableau, un nombre par rayon.

```python
from rayons3d import reflechir, refracter

angles = np.radians([0, 45, 80])
u = np.column_stack([np.sin(angles), 0 * angles, -np.cos(angles)])
normales = np.tile([0, 0, 1.0], (3, 1))
_, R = refracter(u, normales, np.full(3, 1 / 1.5))
print("part réfléchie par le verre à 0, 45 et 80° :", R.round(3))
print("direction réfléchie à 45° :", reflechir(u, normales)[1].round(3))
```

```text
part réfléchie par le verre à 0, 45 et 80° : [0.04  0.05  0.388]
direction réfléchie à 45° : [0.707 0.    0.707]
```

## Lumière et image

### `eclairer`

`eclairer(points, normales, objets, soleil, ambiante=0.35)` : éclairement d'une
surface mate, proportionnel au cosinus de l'angle avec le Soleil, ombres
comprises. Le verre ne fait pas d'ombre.

- `points`, `normales` : points de la surface et normales unitaires ;
- `objets` : la scène, pour les ombres ;
- `soleil` : direction unitaire vers le Soleil ;
- `ambiante` : éclairement à l'ombre, le plein soleil valant 1.

### `lumiere`

`lumiere(p, u, objets, ciel, soleil, rebonds=8, poids=None)` : couleur reçue le long
de chaque rayon. La fonction s'appelle elle-même à chaque réflexion et à chaque
réfraction [2].

- `p`, `u` : points de départ et directions unitaires ;
- `objets` : la scène ;
- `ciel` : fonction `ciel(u)`, couleur des rayons qui ne touchent rien ;
- `soleil` : direction unitaire vers le Soleil ;
- `rebonds` : nombre maximal de réflexions et de réfractions successives ;
- `poids` : part de chaque rayon dans l'image, réservée aux appels successifs ;
  sous 1/1000, le rayon est abandonné.

### `viser`

`viser(oeil, cible, champ, largeur, hauteur)` : directions unitaires des rayons issus
de l'œil, une par pixel, ligne après ligne.

- `oeil`, `cible` : positions de l'œil et du point visé (m) ; la visée ne doit pas
  être verticale ;
- `champ` : angle horizontal de l'image (rad) ;
- `largeur`, `hauteur` : nombre de pixels.

### `photographier`

`photographier(oeil, cible, champ, taille, objets, ciel, soleil, finesse=2)` : l'image,
un tableau `(hauteur, largeur, 3)` de valeurs entre 0 et 1, à donner à `imshow`.

- `oeil`, `cible`, `champ` : comme pour `viser` ;
- `taille` : `(largeur, hauteur)` en pixels ;
- `objets`, `ciel` : comme pour `lumiere` ;
- `soleil` : direction vers le Soleil, de norme quelconque ;
- `finesse` : `finesse`² rayons par pixel, pour lisser les bords. Le temps de
  calcul suit ce nombre.

`photographier` enchaîne `viser` et `lumiere`. On peut les appeler soi-même, par
exemple pour mesurer la lumière reçue dans une seule direction :

```python
from rayons3d import eclairer, lumiere, viser

oeil = np.array([0, -5, 1.5])
rayons = viser(oeil, np.array([0, 0, 0.6]), 0.9, largeur=3, hauteur=1)
print("directions :", rayons.round(2).tolist())
soleil = np.array([-1, -1, 2]) / np.sqrt(6)
couleurs = lumiere(np.tile(oeil, (3, 1)), rayons, scene, ciel, soleil)
print("couleurs :", couleurs.round(2).tolist())

# Deux points du sol : l'un au soleil, l'autre derrière la boule rouge
sol = np.array([[0, -3.0, 0], [-1.0, 0.3, 0]])
verticale = np.tile([0, 0, 1.0], (2, 1))
print("éclairement :", eclairer(sol, verticale, scene, soleil).round(2))
```

```text
directions : [[-0.31, 0.94, -0.17], [0.0, 0.98, -0.18], [0.31, 0.94, -0.17]]
couleurs : [[0.61, 0.15, 0.08], [0.54, 0.68, 0.86], [0.78, 0.79, 0.81]]
éclairement : [0.88 0.35]
```

## Preuves

Ce que contrôle `rayons3d_preuves.py` :

- **Fresnel** : incidence normale, angle de Brewster, réflexion totale.
- **Traversée d'une boule** : mêmes rayons que `rayons.py`.
- **Ciel uniforme** : une boule de verre y est invisible, car toute la lumière est
  conservée. Le défaut vient des rayons arrêtés, et il a une borne exacte.
- **Rayon apparent** et **point vu à travers la boule** : face aux formules.

```python
import runpy

runpy.run_module("rayons3d_preuves", run_name="__main__")
```

```text
Part réfléchie à la surface du verre, n = 1,5 : attendue, calculée
  incidence normale  0.040000  0.040000
  angle de Brewster  0.073964  0.073964
  réflexion totale   1.000000  1.000000
Traversée d'une boule, face à rayons.py, 1000 rayons : écart 8e-15
Boule de verre dans un ciel uniforme, luminosité attendue : 1 partout
  2 rebonds : moyenne 0.9593, minimum 0.750 (au moins 0.750), maximum 1.000
  4 rebonds : moyenne 0.9979, minimum 0.895 (au moins 0.895), maximum 1.000
  8 rebonds : moyenne 0.9997, minimum 0.962 (au moins 0.951), maximum 1.000
Rayon apparent d'une boule : 0.20136 rad, attendu 0.20136
Point vu à travers la boule : -9.00000, attendu -9.00000
```

## Bibliographie

1. A. Appel, « Some techniques for shading machine renderings of solids », *AFIPS
   Spring Joint Computer Conference*, 37 (1968),
   [10.1145/1468075.1468082](https://doi.org/10.1145/1468075.1468082).
2. T. Whitted, « An improved illumination model for shaded display »,
   *Communications of the ACM* 23, 343-349 (1980),
   [10.1145/358876.358882](https://doi.org/10.1145/358876.358882).
