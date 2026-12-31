# Module `champs.py`

Champs électrique et magnétique de sources **connues**, à trois dimensions : des
charges ponctuelles, ou des fils parcourus par un courant. Le champ est la somme
de leurs contributions. Quand on ne connaît que des potentiels, c'est
`laplace.py` qui convient.

Un ensemble de points est un tableau dont le dernier axe contient $`x`$, $`y`$, $`z`$ :
un seul point, une ligne ou une carte entière se calculent d'un coup.

Exemples complets : [`doublet.md`](doublet.md), [`helmholtz.md`](helmholtz.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from champs import electrique, ligne, magnetique, spire

charges, positions = [1e-9, -1e-9], [[-0.05, 0, 0], [0.05, 0, 0]]
e, v = electrique(charges, positions, [0, 0, 0])
print("au milieu : E =", e.round(1), "V/m, V =", v.round(1), "V")


def champ(point):
    return electrique(charges, positions, point)[0]


def pres_de_la_charge(point):
    return np.linalg.norm(point - positions[1]) - 0.004


fig, axe = plt.subplots(figsize=(6, 4.5), layout="constrained")
for angle in np.linspace(0, 2 * np.pi, 16, endpoint=False) + 0.1:
    depart = positions[0] + 0.004 * np.array([np.cos(angle), np.sin(angle), 0])
    points = ligne(champ, depart, 0.5, arret=pres_de_la_charge)
    axe.plot(100 * points[:, 0], 100 * points[:, 1], "tab:blue", linewidth=0.8)
axe.plot([-5, 5], [0, 0], "o", color="tab:red")
axe.set(xlabel="x (cm)", ylabel="y (cm)", aspect="equal")
axe.set(xlim=(-14, 14), ylim=(-10, 10))
plt.show()
```

```text
au milieu : E = [7190.    0.    0.] V/m, V = 0.0 V
```

![Lignes de champ de deux charges opposées](figures/champs_module.png "Les lignes vont de la charge positive à la charge négative")

## Champs

### `electrique`

`electrique(charges, positions, points)` : champ $`\vec E`$ (V/m) et potentiel $`V`$
(V), nul à l'infini.

- `charges` : liste de $`n`$ charges (C) ;
- `positions` : leurs positions (m), $`n`$ lignes de trois nombres ;
- `points` : où calculer le champ (m), ailleurs que sur une charge.

### `magnetique`

`magnetique(sommets, courant, points)` : champ $`\vec B`$ (T) d'un fil en ligne
brisée. La formule est exacte pour chaque segment droit [1].

- `sommets` : sommets du fil (m), dans le sens du courant ; pour un circuit fermé,
  le dernier est égal au premier ;
- `courant` : intensité (A) ;
- `points` : où calculer le champ (m), hors du fil.

Plusieurs fils : on additionne les champs. $`N`$ spires au même endroit : on
multiplie le courant par $`N`$.

### `spire`

`spire(rayon, z=0, segments=200)` : sommets d'une spire d'axe $`(Oz)`$, à donner à
`magnetique`. Le polygone a la même aire que le cercle, ce qui réduit l'erreur.

- `rayon` : rayon de la spire (m) ;
- `z` : cote de son plan (m) ;
- `segments` : nombre de côtés.

```python
b = magnetique(spire(0.1), 2.0, [0, 0, 0])
print(f"centre d'une spire : {1e6 * b[2]:.4f} µT")
print(f"formule mu_0 I / 2R : {1e6 * 4e-7 * np.pi * 2 / 0.2:.4f} µT")

axe_z = np.zeros((5, 3))
axe_z[:, 2] = np.linspace(0, 0.2, 5)
bobine = sum(magnetique(spire(0.1, z), 2.0, axe_z) for z in [-0.05, 0.05])
print("bobines de Helmholtz (µT) :", (1e6 * bobine[:, 2]).round(2))
```

```text
centre d'une spire : 12.5664 µT
formule mu_0 I / 2R : 12.5664 µT
bobines de Helmholtz (µT) : [17.98 17.01 11.14  5.57  2.79]
```

## Lignes de champ

### `ligne`

`ligne(champ, depart, longueur, arret=None, points=300)` : ligne de champ issue
d'un point. Renvoie ses points, une ligne du tableau par point.

- `champ` : fonction `champ(point)` qui renvoie un vecteur, électrique ou
  magnétique ;
- `depart` : point de départ (m), où le champ n'est pas nul ;
- `longueur` : longueur suivie (m) ; négative, elle remonte la ligne ;
- `arret` : fonction `arret(point)` ; la ligne s'arrête quand elle s'annule. Il
  en faut une près d'une charge, où le champ est infini ;
- `points` : nombre de points renvoyés.

La densité des lignes tracées dépend des départs choisis : elle ne mesure pas le
champ.

## Constantes

| Nom | Valeur |
| --- | --- |
| `K_COULOMB` | $`1 / (4 \pi \varepsilon_0)`$ = 8,9875518·10⁹ N·m²/C² |
| `K_BIOT` | $`\mu_0 / (4 \pi)`$ = 10⁻⁷ T·m/A, à 10⁻⁹ près |

## Preuves

Ce que contrôle `champs_preuves.py` :

- **Axe d'une spire** : comparaison à la formule exacte.
- **Fil très long** : $`\mu_0 I / (2 \pi r)`$.
- **Théorème d'Ampère** : la circulation vaut $`\mu_0 I`$ autour du fil, 0 à côté.
- **Théorème de Gauss** : le flux vaut $`q / \varepsilon_0`$ si la charge est dans la
  sphère, 0 sinon.
- **Ligne de champ d'un fil** : c'est un cercle.

```python
import runpy

runpy.run_module("champs_preuves", run_name="__main__")
```

```text
Axe d'une spire : plus grand écart relatif à la formule
  50, 100, 200 segments : 5.2e-07, 3.2e-08, 2.0e-09
Fil très long : attendu 6.000000e-05 T, obtenu 6.000000e-05 T
Théorème d'Ampère, circulation / (mu_0 I)
  autour du fil 1.000000, à côté 5.1e-18
Théorème de Gauss, flux / (q / epsilon_0), charge à 10 cm du centre
  sphère de 20 cm 1.000000, de 5 cm 2.5e-15
Ligne de champ d'un fil : rayon constant à 9e-07 près
```

## Bibliographie

1. J. D. Hanson, S. P. Hirshman, « Compact expressions for the Biot-Savart fields
   of a filamentary segment », *Physics of Plasmas* 9, 4410-4412 (2002),
   [10.1063/1.1507589](https://doi.org/10.1063/1.1507589).
