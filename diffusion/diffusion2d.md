# Module `diffusion2d.py`

Diffusion à deux dimensions, sur un rectangle à mailles carrées, par le schéma
explicite. L'équation est celle de [`diffusion.md`](diffusion.md). Le rectangle est isolé ; des
points choisis peuvent garder une température imposée.

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from diffusion2d import evoluer2d

# Plaque d'acier de 20 cm x 10 cm, avec un disque maintenu à 100 °C
dx = 0.002
y, x = np.mgrid[0:51, 0:101] * dx
disque = np.hypot(x - 0.05, y - 0.05) < 0.015
plaque = np.where(disque, 100.0, 20.0)
finale = evoluer2d(plaque, dx, d=1.28e-5, duree=120, masque=disque)
print(f"au centre de la plaque, après 2 min : {finale[25, 50]:.1f} °C")

fig, axe = plt.subplots(figsize=(7, 3.5), layout="constrained")
carte = axe.pcolormesh(100 * x, 100 * y, finale, cmap="inferno")
axe.contour(100 * x, 100 * y, finale, [30, 50, 70, 90], colors="white")
axe.set(xlabel="x (cm)", ylabel="y (cm)", aspect="equal")
fig.colorbar(carte, label="température (°C)")
plt.show()
```

```text
au centre de la plaque, après 2 min : 48.3 °C
```

![Carte de température d'une plaque autour d'un disque chaud](figures/diffusion2d_module.png "Les isothermes arrivent perpendiculairement aux bords isolés")

## Fonctions

### `evoluer2d`

`evoluer2d(temp0, dx, d, duree, masque=None, source=0, r=0.2)` : température
après la durée demandée, un tableau de même forme que `temp0`.

- `temp0` : températures de départ, un tableau à deux dimensions ;
- `dx` : maille (m), la même dans les deux directions ;
- `d` : diffusivité (m²/s) ;
- `duree` : durée (s) ;
- `masque` : tableau de booléens, vrai là où la température garde sa valeur de
  départ ; sans lui, tout est libre ;
- `source` : en K/s, un nombre ou un tableau ;
- `r` : valeur de $`D \, dt / dx^2`$, qui fixe le pas de temps ; au-delà de 1/4 le
  schéma est instable, et la fonction lève `ValueError`.

Le nombre de pas est $`D \, t / (r \, dx^2)`$ : diviser la maille par 2 multiplie le
temps de calcul par 16.

### `laplacien`

`laplacien(temp, dx)` : laplacien à cinq points (K/m²), dans un rectangle isolé.
Ce qui sort d'une maille entre dans l'autre : la somme de $`T`$ se conserve.

- `temp` : tableau de températures ;
- `dx` : maille (m).

```python
from diffusion2d import laplacien

hasard = np.random.default_rng(0)
temp = hasard.uniform(0, 100, (30, 40))
print(f"somme du laplacien : {abs(laplacien(temp, 1.0).sum()):.0e}")
apres = evoluer2d(temp, 1.0, 1.0, 50)
print(f"moyenne avant {temp.mean():.6f}, après {apres.mean():.6f}")
print(f"écart-type avant {temp.std():.2f}, après {apres.std():.2f}")
```

```text
somme du laplacien : 3e-13
moyenne avant 51.177353, après 51.177353
écart-type avant 28.66, après 0.93
```

## Preuves

Elles sont dans `diffusion_preuves.py`, et leurs résultats dans [`diffusion.md`](diffusion.md) :
erreur sur un mode propre, divisée par 4 quand la maille est divisée par 2, seuil
de stabilité à 1/4, étalement d'une tache en $`2 D t`$ dans chaque direction.
