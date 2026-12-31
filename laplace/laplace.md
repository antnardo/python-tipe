# Module `laplace.py`

Potentiel entre des conducteurs, à deux ou trois dimensions. On résout

```math
\Delta V + s = 0
```

sur une grille à mailles carrées, où $`s = \rho / \varepsilon_0`$ est le plus
souvent nul. Le même calcul donne une température en régime permanent.

Certains points gardent un potentiel imposé : ce sont les électrodes. Un bord de
la grille où rien n'est imposé est un **plan de symétrie** : le champ y est
tangent. Pour enfermer le tout dans une boîte à la masse, on impose $`V = 0`$ sur
les bords.

Exemples complets : [`condensateur.md`](condensateur.md), [`paratonnerre.md`](paratonnerre.md).

## Premier calcul

```python
import matplotlib.pyplot as plt
import numpy as np

from laplace import champ, direct

# Fil carré à 100 V dans une boîte de 10 cm à la masse
n, dx = 101, 0.001
v, impose = np.zeros((n, n)), np.zeros((n, n), bool)
impose[[0, -1], :] = impose[:, [0, -1]] = True  # les parois, à 0 V
fil = np.zeros((n, n), bool)
fil[45:56, 25:36] = True
v[fil], impose[fil] = 100, True

v = direct(v, impose)
ey, ex = champ(v, dx)  # premier axe du tableau : y ; second : x
print(f"potentiel au centre : {v[50, 50]:.2f} V")
print(f"champ au centre : {np.hypot(ex, ey)[50, 50]:.0f} V/m")

x = 100 * dx * np.arange(n)
fig, axe = plt.subplots(figsize=(6, 5), layout="constrained")
carte = axe.contourf(x, x, v, 20, cmap="viridis")
axe.streamplot(x, x, ex, ey, color="white", linewidth=0.6, density=1.2)
axe.set(xlabel="x (cm)", ylabel="y (cm)", aspect="equal")
fig.colorbar(carte, label="potentiel (V)")
plt.show()
```

```text
potentiel au centre : 47.67 V
champ au centre : 2053 V/m
```

![Potentiel et lignes de champ autour d'un fil dans une boîte](figures/laplace_module.png "Les lignes de champ arrivent perpendiculairement aux conducteurs")

## Arguments communs

Les trois méthodes prennent les deux mêmes tableaux :

- `v` : les potentiels imposés là où ils le sont, n'importe quoi ailleurs, par
  exemple 0 ;
- `impose` : tableau de booléens de même forme, vrai sur les électrodes.

| Méthode | Principe | Usage |
| --- | --- | --- |
| `jacobi` | la moyenne des voisins, répétée | comprendre |
| `sor` | la même, accélérée | grandes grilles à trois dimensions |
| `direct` | un système linéaire, résolu d'un coup | tout le reste |

## Méthode directe

### `direct`

`direct(v, impose, source=0, dx=1)` : renvoie le potentiel. Il n'y a pas de
critère d'arrêt à choisir [1].

- `v`, `impose` : voir plus haut ;
- `source` : $`\rho / \varepsilon_0`$ (V/m²), un nombre ou un tableau ;
- `dx` : maille (m), utile seulement avec une source.

### `laplacien_1d`

`laplacien_1d(n)` : matrice creuse de $`V_{i-1} - 2 V_i + V_{i+1}`$, avec les bords
en plans de symétrie. `direct` l'assemble pour chaque axe.

- `n` : nombre de points.

```python
from laplace import laplacien_1d

print(laplacien_1d(4).toarray())
```

```text
[[-2.  2.  0.  0.]
 [ 1. -2.  1.  0.]
 [ 0.  1. -2.  1.]
 [ 0.  0.  2. -2.]]
```

## Méthodes itératives

### `jacobi`

`jacobi(v, impose, precision=1e-08, maximum=1000000)` : remplace chaque point
libre par la moyenne de ses voisins, jusqu'à l'équilibre [2]. Renvoie le potentiel
et le nombre d'itérations.

- `v`, `impose` : voir plus haut ;
- `precision` : écart maximal entre deux itérations (V) ; **l'erreur restante est
  bien plus grande**, voir les preuves ;
- `maximum` : nombre maximal d'itérations, au-delà duquel la fonction lève
  `RuntimeError`.

### `sor`

`sor(v, impose, precision=1e-08, maximum=100000)` : même moyenne, utilisée
aussitôt et amplifiée [3]. Mêmes arguments, même résultat, bien moins
d'itérations.

- `v`, `impose`, `precision`, `maximum` : comme pour `jacobi`.

### `moyenne_voisins`

`moyenne_voisins(v)` : moyenne des 4 voisins dans le plan, des 6 dans l'espace.
Au bord, le voisin manquant est l'image du voisin intérieur.

- `v` : tableau à deux ou trois dimensions.

```python
from laplace import jacobi, moyenne_voisins, sor

print(moyenne_voisins(np.array([[0.0, 1, 2], [3, 4, 5], [6, 7, 8]])))

petit, bords = np.zeros((31, 31)), np.zeros((31, 31), bool)
bords[[0, -1], :] = bords[:, [0, -1]] = True
petit[0] = 100  # un côté à 100 V
exact = direct(petit, bords)
for methode in [jacobi, sor]:
    resultat, iterations = methode(petit, bords)
    ecart = np.max(abs(resultat - exact))
    print(f"{methode.__name__:<7} {iterations:>5} itérations, écart {ecart:.0e} V")
print(f"au centre : {exact[15, 15]:.4f} V")
```

```text
[[2.  2.5 3. ]
 [3.5 4.  4.5]
 [5.  5.5 6. ]]
jacobi   3080 itérations, écart 2e-06 V
sor       115 itérations, écart 4e-08 V
au centre : 25.0000 V
```

Au centre, on attend 25 V : c'est la moyenne des quatre côtés.

## Exploitation

### `champ`

`champ(v, dx)` : composantes de $`\vec E = -\vec{\text{grad}} \, V`$ (V/m), dans une
liste, **dans l'ordre des axes du tableau** : pour `v[ligne, colonne]`, $`E_y`$
d'abord, $`E_x`$ ensuite.

- `v` : potentiel ;
- `dx` : maille (m).

Près d'un coin de conducteur, le champ augmente quand la maille diminue : c'est
l'effet de pointe, et la valeur lue n'y a pas de sens.

### `charge`

`charge(v, region, dx)` : charge contenue dans une région, par le théorème de
Gauss. À deux dimensions, en C/m ; à trois, en C.

- `v` : potentiel ;
- `region` : tableau de booléens qui entoure le conducteur, sans toucher un bord
  de symétrie ;
- `dx` : maille (m).

### La constante `EPSILON_0`

Permittivité du vide, 8,8541878·10⁻¹² F/m.

```python
from laplace import charge

region = np.zeros((n, n), bool)
region[40:61, 20:41] = True
q = charge(v, region, dx)
print(f"charge {q:.3e} C/m, capacité {1e12 * q / 100:.1f} pF/m")
```

```text
charge 2.726e-09 C/m, capacité 27.3 pF/m
```

## Preuves

Ce que contrôle `laplace_preuves.py` :

- **Boîte à solution connue** : l'erreur est divisée par 4 quand la maille est
  divisée par 2.
- **Trois méthodes** : elles donnent le même potentiel.
- **Le piège de Jacobi** : s'arrêter quand deux itérations diffèrent de 10⁻⁴
  laisse une erreur mille fois plus grande.
- **Plan de symétrie** : une demi-boîte donne le résultat de la boîte entière.
- **Théorème de Gauss** : la charge ne dépend pas du contour choisi.

```python
import runpy

runpy.run_module("laplace_preuves", run_name="__main__")
```

```text
Boîte à solution connue : erreur, le nombre d'intervalles doublant
  2D  n = 20 : 7.1e-04, n = 40 : 1.8e-04, n = 80 : 4.5e-05   divisée par 4.0
  3D  n = 6 : 1.1e-02, n = 12 : 3.1e-03, n = 24 : 7.8e-04   divisée par 3.9
Les trois méthodes, n = 80 : itérations, écart à la méthode directe
  jacobi   19078   1e-07
  sor        290   1e-09
Le piège : arrêter Jacobi quand deux itérations sont proches
  écart entre itérations 1e-04 : erreur 1.1e-01
  écart entre itérations 1e-06 : erreur 1.3e-03
  écart entre itérations 1e-08 : erreur 3.5e-05
Plan de symétrie : écart à la boîte entière 1e-15
Charge à travers quatre contours : 32.895413, 32.895413, 32.895413, 32.895413 pC/m
Charge d'espace uniforme : attendu 1.000000, obtenu 1.000000
```

## Bibliographie

1. J. W. Demmel et al., « A supernodal approach to sparse partial pivoting »,
   *SIAM Journal on Matrix Analysis and Applications* 20, 720-755 (1999),
   [10.1137/S0895479895291765](https://doi.org/10.1137/S0895479895291765).
2. C. G. J. Jacobi, *Astronomische Nachrichten* 22, 297-306 (1845),
   [10.1002/asna.18450222002](https://doi.org/10.1002/asna.18450222002).
3. S. P. Frankel, « Convergence rates of iterative treatments of partial
   differential equations », *Mathematics of Computation* 4, 65-75 (1950),
   [10.1090/S0025-5718-1950-0046149-3](https://doi.org/10.1090/S0025-5718-1950-0046149-3).
