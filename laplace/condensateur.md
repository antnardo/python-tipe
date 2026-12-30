# Condensateur plan et effets de bord

On calcule le champ entre deux plaques et autour, puis la capacité, plus grande
que ne le dit le cours. Le script est `condensateur.py`.

## Le problème

Deux plaques très longues, larges de $`\ell`$ = 10 cm et distantes de $`e`$ = 2 cm,
sont à +5 V et −5 V. On les regarde en coupe. Hors des conducteurs, le potentiel
obéit à l'équation de Laplace :

```math
\frac{\partial^2 V}{\partial x^2} + \frac{\partial^2 V}{\partial z^2} = 0
```

On enferme le tout dans une boîte à la masse, de 60 cm de côté, parce qu'une
grille a forcément un bord.

## L'algorithme

Sur une grille à mailles carrées, l'équation dit que chaque point libre a pour
potentiel la **moyenne de ses quatre voisins**. Trois façons d'y arriver :

1. **Jacobi** [1] : remplacer chaque point par cette moyenne, et recommencer.
   Très simple, très lent.
2. **Sur-relaxation**, ou SOR [2] : la même moyenne, utilisée aussitôt et
   amplifiée. Soixante fois moins d'itérations sur l'essai des preuves.
3. **Méthode directe** : ces moyennes forment un système linéaire, avec presque
   que des zéros. `spsolve` le résout en une fois [3].

L'exemple prend la troisième. Les deux autres montrent la méthode, et servent de
contrôle.

## Le code

Un tableau `v` porte les potentiels, un tableau de booléens `impose` dit où ils
sont fixés :

```python
impose[[0, -1]] = impose[:, [0, -1]] = True  # la boîte, à 0 V

haut = np.zeros_like(impose)
haut[milieu + demi_ecart, milieu - demi_largeur : milieu + demi_largeur + 1] = True
bas = haut[::-1]
v[haut], v[bas] = tension / 2, -tension / 2
v = direct(v, impose | haut | bas)
```

La charge d'une plaque vient du théorème de Gauss, appliqué à un contour qui
l'entoure, par la fonction `charge`.

## Le résultat

![Champ, équipotentielles et lignes de champ du condensateur](figures/condensateur.png "Le champ est uniforme entre les plaques, et déborde aux extrémités")

Entre les plaques, le champ est uniforme et vaut $`U/e`$ = 500 V/m. Il déborde
largement sur les côtés.

| Capacité par mètre de longueur | Valeur |
| --- | --- |
| condensateur infini, $`\varepsilon_0 \ell / e`$ | 44,3 pF/m |
| calculée | 58,4 pF/m |
| formule de Palmer, bords compris [4] | 56,8 pF/m |

Négliger les bords fait perdre un quart de la capacité, pour un écart cinq fois
plus petit que la largeur.

## Les preuves

**Sur ce problème**, on change ce qui est arbitraire :

| Maille | Boîte | Capacité |
| --- | --- | --- |
| 5 mm | 60 cm | 59,46 pF/m |
| 2,5 mm | 60 cm | 58,55 pF/m |
| 2 mm | 60 cm | 58,38 pF/m |
| 2,5 mm | 20 cm | 60,47 pF/m |
| 2,5 mm | 80 cm | 58,45 pF/m |

La valeur descend quand la maille s'affine et quand la boîte grandit : elle va
vers 57,5 pF/m environ, à 1 % de la formule de Palmer, elle-même approchée.

**Sur des cas simples**, par `laplace_preuves.py` :

| Vérification | Résultat |
| --- | --- |
| boîte à solution connue, maille divisée par 2 | erreur divisée par 4,0 en 2D, 3,9 en 3D |
| Jacobi et SOR face à la méthode directe | écarts de 10⁻⁷ et 10⁻⁹ |
| itérations pour 80 intervalles | 19 078 pour Jacobi, 290 pour SOR |
| charge vue à travers quatre contours | identique à 10⁻⁶ près |

> [!WARNING]
> Arrêter Jacobi quand deux itérations diffèrent de moins de 10⁻⁴ laisse 11 %
> d'erreur sur la boîte à solution connue. Une itération lente ressemble à une
> itération finie : **l'écart entre itérations n'est pas l'erreur**.

## Les limites

- Au bord des plaques, le champ calculé dépend de la maille : dans la réalité,
  il dépend de l'arrondi du métal.
- Les plaques sont supposées très longues. Un condensateur carré demande un
  calcul en 3D, que `direct` accepte aussi, avec un tableau à trois indices.
- En 3D, le temps et la mémoire augmentent très vite : une dizaine de secondes
  pour 40 intervalles par côté.

## À adapter

- La forme des électrodes : n'importe quel tableau de booléens.
- La grandeur : une température en régime permanent obéit à la même équation.
- Une charge entre les électrodes : l'argument `source`, qui vaut
  $`\rho/\varepsilon_0`$.

## Bibliographie

1. C. G. J. Jacobi, *Astronomische Nachrichten* 22, 297-306 (1845),
   [10.1002/asna.18450222002](https://doi.org/10.1002/asna.18450222002).
2. S. P. Frankel, *Mathematics of Computation* 4, 65-75 (1950),
   [10.1090/S0025-5718-1950-0046149-3](https://doi.org/10.1090/S0025-5718-1950-0046149-3).
3. J. W. Demmel et al., *SIAM Journal on Matrix Analysis and Applications* 20,
   720-755 (1999),
   [10.1137/S0895479895291765](https://doi.org/10.1137/S0895479895291765).
4. H. B. Palmer, « The capacitance of a parallel-plate capacitor by the
   Schwartz-Christoffel transformation », *Electrical Engineering* 56, 363-368
   (1937), [10.1109/EE.1937.6540485](https://doi.org/10.1109/EE.1937.6540485).
5. P. O. J. Scherer, *Computational Physics*, 3ᵉ éd., Springer, 2017, § 5.5 et
   18.1, [10.1007/978-3-319-61088-7](https://doi.org/10.1007/978-3-319-61088-7).
   Pour lire les méthodes expliquées.
