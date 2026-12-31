# Module `ondes.py`

Propagation d'ondes à une dimension. Deux outils différents :

- `corde` résout l'équation de D'Alembert pas à pas, avec des extrémités fixes ;
- `paquet` fait avancer une onde de relation de dispersion quelconque, par
  transformée de Fourier, en un seul calcul par instant.

Exemples complets : [`corde_pincee.md`](corde_pincee.md), [`vagues.md`](vagues.md).

## Corde vibrante

### `corde`

`corde(y0, v0, dx, celerite, duree, nombre_cfl=1.0)` : résout
$`\partial^2 y / \partial t^2 = c^2 \, \partial^2 y / \partial x^2`$. Renvoie les
instants et les formes, une ligne par instant.

- `y0`, `v0` : forme (m) et vitesse (m/s) de départ, en chaque point ; `y0` doit
  être nulle aux deux bouts, et `v0` peut être le nombre 0 ;
- `dx` : écart entre deux points (m) ;
- `celerite` : $`c = \sqrt{T / \mu}`$ (m/s) ;
- `duree` : durée (s), arrondie à un nombre entier de pas ;
- `nombre_cfl` : $`c \, dt / dx`$, qui fixe le pas de temps. Au-dessus de 1, tout
  diverge [1]. À 1 exactement, le schéma est exact.

```python
import matplotlib.pyplot as plt
import numpy as np

from ondes import centre_largeur, corde, paquet

x = np.linspace(0, 1, 201)  # corde de 1 m
bosse = np.exp(-(((x - 0.3) / 0.05) ** 2))
bosse[[0, -1]] = 0
t, y = corde(bosse, 0, dx=x[1], celerite=100.0, duree=0.02)
print(f"{len(t)} instants, pas de {1e6 * t[1]:.0f} µs")
ecart = abs(y[-1] - y[0]).max()
print(f"retour à la forme de départ après {t[-1]:.2f} s, à {ecart:.0e} près")

fig, axe = plt.subplots(figsize=(7, 3.5), layout="constrained")
for i in [0, 40, 100]:
    axe.plot(x, y[i], label=f"{1e3 * t[i]:.0f} ms")
axe.set(xlabel="x (m)", ylabel="y")
axe.legend()
plt.show()
```

```text
401 instants, pas de 50 µs
retour à la forme de départ après 0.02 s, à 8e-16 près
```

![Une bosse se sépare en deux et se réfléchit aux extrémités](figures/ondes_module.png "La bosse se sépare en deux moitiés, qui se retournent en se réfléchissant")

## Milieu dispersif

### `paquet`

`paquet(onde0, dx, pulsation, instants)` : chaque composante de Fourier [2] avance à
sa propre vitesse de phase, $`\omega(k)/k`$. Renvoie une ligne par instant.

- `onde0` : onde de départ, **complexe** : $`e^{ikx}`$ va vers les $`x`$ croissants ;
  la partie réelle du résultat est l'onde observée ;
- `dx` : écart entre deux points (m) ;
- `pulsation` : la relation de dispersion, une fonction $`\omega(k)`$ qui accepte
  des tableaux et des $`k`$ négatifs ;
- `instants` : un instant ou une liste (s), dans n'importe quel ordre.

L'espace est périodique : une onde qui sort à droite rentre à gauche. On prend
donc un domaine bien plus grand que le trajet.

### `centre_largeur`

`centre_largeur(onde, x)` : position moyenne et écart-type, pondérés par
$`|\psi|^2`$. Le déplacement du centre donne la **vitesse de groupe**.

- `onde` : ce que renvoie `paquet`, ou une seule ligne ;
- `x` : abscisses (m).

```python
x = np.linspace(-200, 600, 4096, endpoint=False)
k0 = 2 * np.pi / 10  # vagues de 10 m
depart = np.exp(-((x / 40) ** 2) + 1j * k0 * x)


def houle(k):
    return np.sign(k) * np.sqrt(9.81 * abs(k))  # eau profonde


onde = paquet(depart, x[1] - x[0], houle, [0, 100])
centre, largeur = centre_largeur(onde, x)
print(f"vitesse de phase     {houle(k0) / k0:.2f} m/s")
print(f"vitesse du paquet    {(centre[1] - centre[0]) / 100:.2f} m/s")
print(f"largeur : {largeur[0]:.1f} m, puis {largeur[1]:.1f} m")
```

```text
vitesse de phase     3.95 m/s
vitesse du paquet    1.98 m/s
largeur : 20.0 m, puis 20.4 m
```

Le paquet avance deux fois moins vite que ses crêtes, et il s'étale.

## Preuves

Ce que contrôle `ondes_preuves.py` :

- **Mode propre** : l'erreur est divisée par 4 quand on double le nombre de
  points ; elle disparaît pour $`c \, dt / dx = 1`$.
- **Corde frappée** : une vitesse de départ, sans déplacement.
- **Stabilité** : à $`c \, dt / dx = 1{,}01`$, l'amplitude explose.
- **Paquet quantique libre** : centre et largeur ont une formule exacte.

```python
import runpy

runpy.run_module("ondes_preuves", run_name="__main__")
```

```text
Mode propre d'une corde : erreur, le nombre d'intervalles doublant
  c dt / dx = 0,5 : 3.7e-03, 9.3e-04, 2.3e-04
  divisée par 4.0 (ordre 2)
  c dt / dx = 1 : 2e-15, le schéma est exact
Corde frappée, 200 intervalles : erreur 8.4e-06
Stabilité : amplitude après 400 pas, 0,5 au départ
  c dt / dx = 0.99  5.0e-01
  c dt / dx = 1.0   5.0e-01
  c dt / dx = 1.01  3.1e+44
Paquet quantique libre : attendu, obtenu
  centre  15.000000  15.000000
  largeur 1.802776  1.802776
  norme : variation 2e-16
```

## Bibliographie

1. R. Courant, K. Friedrichs, H. Lewy, *Mathematische Annalen* 100, 32-74 (1928),
   [10.1007/BF01448839](https://doi.org/10.1007/BF01448839).
2. J. W. Cooley, J. W. Tukey, *Mathematics of Computation* 19, 297-301 (1965),
   [10.1090/S0025-5718-1965-0178586-1](https://doi.org/10.1090/S0025-5718-1965-0178586-1).
