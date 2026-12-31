# Module `diffusion.py`

Diffusion à une dimension : température dans une barre, concentration... On
résout

```math
\frac{\partial T}{\partial t} = D \frac{\partial^2 T}{\partial x^2} + s(t)
```

sur des points régulièrement espacés. À chaque bout, on impose soit la valeur,
soit le flux entrant. Le cas à deux dimensions est dans [`diffusion2d.md`](diffusion2d.md).

Exemples complets : [`barre.md`](barre.md), [`onde_thermique.md`](onde_thermique.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from diffusion import evoluer, valeur

x = np.linspace(0, 0.5, 101)  # barre de 50 cm
cuivre = 1.17e-4  # diffusivité (m²/s)
instants = [10, 60, 300, 3000]
profils = evoluer(
    np.full(101, 20.0),
    dx=x[1],
    d=cuivre,
    instants=instants,
    dt=0.5,
    gauche=valeur(lambda t: 100),
    droite=valeur(lambda t: 20),
)
print("température au milieu (°C) :", profils[:, 50].round(1))

fig, axe = plt.subplots(figsize=(7, 3.5), layout="constrained")
for t, profil in zip(instants, profils, strict=True):
    axe.plot(100 * x, profil, label=f"{t} s")
axe.set(xlabel="x (cm)", ylabel="température (°C)")
axe.legend()
plt.show()
```

```text
température au milieu (°C) : [20.  22.8 47.2 60. ]
```

![Profils de température à quatre instants](figures/diffusion_module.png "Le profil devient une droite : c'est le régime permanent")

## Conditions aux bords

### `Bord`

Condition à un bout. On la fabrique avec `valeur` ou `flux`.

- `impose` : vrai si la température est donnée, faux si c'est le gradient ;
- `fonction` : cette valeur (K) ou ce gradient entrant (K/m), en fonction du
  temps.

### `valeur`

`valeur(fonction)` : température imposée.

- `fonction` : fonction du temps, par exemple `lambda t: 20`.

### `flux`

`flux(densite, conductivite)` : flux entrant imposé, positif s'il chauffe la
barre, à gauche comme à droite.

- `densite` : densité de flux (W/m²), fonction du temps ;
- `conductivite` : conductivité thermique du matériau (W/m/K).

### La constante `ISOLE`

Un bout que rien ne traverse. C'est le choix par défaut des deux côtés.

## Résolution

### `evoluer`

`evoluer(temp0, dx, d, instants, dt, gauche=ISOLE, droite=ISOLE, source=None, theta=0.5)` :
températures aux instants demandés, une ligne par instant.

- `temp0` : profil à $`t = 0`$ ;
- `dx` : écart entre deux points (m) ;
- `d` : diffusivité (m²/s), $`D = \lambda / (\rho c)`$ ;
- `instants` : liste croissante d'instants (s) ;
- `dt` : pas de temps maximal (s), raccourci pour tomber juste sur chaque
  instant ;
- `gauche`, `droite` : conditions aux deux bouts ;
- `source` : fonction `source(t)` en K/s, un nombre ou un tableau de la taille de
  `temp0` ; pour une puissance volumique $`p`$, c'est $`p / (\rho c)`$ ;
- `theta` : le schéma, voir le tableau.

| `theta` | Schéma | Stable | Ordre en temps |
| --- | --- | --- | --- |
| 0 | explicite | si $`D \, dt / dx^2 \leq 1/2`$ [1] | 1 |
| 0,5 | Crank-Nicolson [2] | toujours | 2 |
| 1 | implicite | toujours | 1 |

Un pas instable lève une erreur, qui donne le pas maximal :

```python
try:
    evoluer(np.zeros(101), 0.005, cuivre, [10], dt=0.5, theta=0)
except ValueError as erreur:
    print(erreur)
```

```text
Instable : il faut dt <= 0.107 s
```

Crank-Nicolson est toujours stable, mais il oscille après un saut brutal de
température si $`dt`$ est trop grand. On réduit alors $`dt`$, ou l'on prend
`theta=1`.

```python
from diffusion import ISOLE, energie, flux

# Barre d'acier isolée à droite, chauffée à gauche par 5000 W/m²
conductivite, rho_c = 50.0, 3.9e6
chauffee = evoluer(
    np.zeros(101),
    0.005,
    conductivite / rho_c,
    [600],
    dt=1,
    gauche=flux(lambda t: 5000, conductivite),
    droite=ISOLE,
)
print(f"énergie reçue  : {5000 * 600:.4e} J/m²")
print(f"énergie stockée : {rho_c * energie(chauffee[0], 0.005):.4e} J/m²")
```

```text
énergie reçue  : 3.0000e+06 J/m²
énergie stockée : 3.0000e+06 J/m²
```

### `derivee`

`derivee(temp, t, dx, d, gauche, droite)` : $`\partial T / \partial t`$ en chaque
point (K/s), sans la source. `evoluer` s'en sert ; elle peut aussi être donnée à
`solve_ivp`. Un point du bord ne borde qu'une demi-maille, d'où un facteur 2 :
c'est ce qui conserve l'énergie.

- `temp` : températures à l'instant `t` ;
- `t` : instant (s), pour les conditions aux bords ;
- `dx`, `d` : comme pour `evoluer` ;
- `gauche`, `droite` : conditions aux bords ; là où la température est imposée,
  la dérivée renvoyée est nulle.

### `matrice`

`matrice(n, r, gauche, droite)` : matrice du système à résoudre à chaque pas,
$`1 - r \Delta`$, sous la forme de trois diagonales, pour
`scipy.linalg.solve_banded`.

- `n` : nombre de points ;
- `r` : $`\theta \, D \, dt / dx^2`$ ;
- `gauche`, `droite` : conditions aux bords.

```python
from diffusion import derivee, matrice

print(derivee(np.array([0.0, 1, 4, 9]), 0, 1.0, 1.0, ISOLE, ISOLE))
print(matrice(4, 0.5, valeur(lambda t: 0), ISOLE))
```

```text
[  2.   2.   2. -10.]
[[-0.5  0.  -0.5 -0.5]
 [ 1.   2.   2.   2. ]
 [-0.5 -0.5 -1.  -0.5]]
```

## Exploitation

### `energie`

`energie(temp, dx)` : $`\int T \, dx`$ (K·m), par la méthode des trapèzes. On
multiplie par $`\rho c`$ pour obtenir une énergie par unité de surface (J/m²).

- `temp` : un profil ;
- `dx` : écart entre deux points (m).

## Preuves

`diffusion_preuves.py` vérifie ce module et `diffusion2d.py`.

- **Mode propre** : face à $`\sin(\pi x) \, e^{-\pi^2 t}`$, l'erreur est divisée
  par 4 quand on double le nombre de points, sauf pour le schéma implicite, dont
  l'erreur suit $`dt`$.
- **Stabilité** : juste au-dessus du seuil, tout diverge.
- **Barre isolée** : l'énergie se conserve, ce que ne fait pas l'écriture
  courante qui recopie la valeur voisine au bord.
- **Flux, source, étalement** : trois cas à solution connue.

```python
import runpy

runpy.run_module("diffusion_preuves", run_name="__main__")
```

```text
Mode propre : erreur maximale, le nombre d'intervalles doublant
  explicite, r = 0,4             1.1e-03   2.6e-04   6.6e-05   divisée par 4.0
  Crank-Nicolson, dt = dx/10     6.8e-04   1.7e-04   4.3e-05   divisée par 4.0
  implicite, dt = dx/10          9.6e-03   4.7e-03   2.3e-03   divisée par 2.0
  explicite en 2D                1.1e-03   2.6e-04             divisée par 4.0
Stabilité : maximum après 1500 pas
  1D r = 0.49 : 1e-02, r = 0.51 : 1e+17
  2D r = 0.24 : 4e-10, r = 0.26 : 3e+40
Barre isolée : variation relative de l'énergie
  bilan de la demi-maille 2e-16, recopie du voisin 2.6e-02
Autres cas : attendu, obtenu
  flux imposé (K.m)     7.500000  7.500000
  source uniforme (K)   1.000000  1.000000
  étalement en 2D (m²)  0.490000  0.489972
```

## Bibliographie

1. R. Courant, K. Friedrichs, H. Lewy, *Mathematische Annalen* 100, 32-74 (1928),
   [10.1007/BF01448839](https://doi.org/10.1007/BF01448839).
2. J. Crank, P. Nicolson, *Mathematical Proceedings of the Cambridge
   Philosophical Society* 43, 50-67 (1947),
   [10.1017/S0305004100023197](https://doi.org/10.1017/S0305004100023197).
