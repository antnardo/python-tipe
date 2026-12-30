# Barre chauffée à un bout

On suit la température d'une barre d'aluminium, du premier instant au régime
permanent. Le script est `barre.py`.

## Le problème

Une barre de longueur $`L`$ = 50 cm est à 20 °C. À $`t = 0`$, on porte un bout à 100
°C, l'autre reste à 20 °C. Les côtés sont isolés. La température obéit à :

```math
\frac{\partial T}{\partial t} = D \frac{\partial^2 T}{\partial x^2} \qquad \text{avec} \quad D = \frac{\lambda}{\rho c}
```

Pour l'aluminium pur, les tables donnent $`\lambda`$ = 237 W/m/K, $`\rho`$ = 2700
kg/m³ et $`c`$ = 897 J/kg/K, donc $`D`$ = 9,8·10⁻⁵ m²/s. L'ordre de grandeur de la
durée est $`L^2/D`$, soit 43 minutes.

## L'algorithme

On découpe la barre en points écartés de $`\Delta x`$, et la dérivée seconde
devient :

```math
\frac{\partial^2 T}{\partial x^2} \approx \frac{T_{i+1} - 2 T_i + T_{i-1}}{\Delta x^2}
```

Le schéma **explicite** calcule la température suivante à partir de la présente.
Il est simple, mais explose si $`r = D \Delta t / \Delta x^2`$ dépasse 1/2 [1]. Le
schéma de **Crank-Nicolson** [2] prend la moyenne des dérivées au début et à la
fin du pas. Il faut alors résoudre un système à trois diagonales à chaque pas,
ce que fait `solve_banded`, mais il est stable pour tout $`\Delta t`$, et plus
précis.

Le réglage `theta` choisit : 0 pour l'explicite, 1/2 pour Crank-Nicolson.

## Le code

```python
x = np.linspace(0, longueur, intervalles + 1)
depart = np.full(len(x), froid, float)
profils = evoluer(
    depart, x[1], d, instants, dt, valeur(lambda t: chaud), valeur(lambda t: froid)
)
```

Chaque bout reçoit une condition : `valeur(...)` impose la température,
`flux(...)` la puissance par unité de surface, `ISOLE` un flux nul. Ce sont des
fonctions du temps.

## Le résultat

![Profils de température à cinq instants](figures/barre.png "Le profil devient une droite en régime permanent")

La chaleur gagne la barre, puis le profil devient linéaire. Le milieu est encore
à 20 °C après 10 s, à 44 °C après 5 min, à 59,5 °C après 20 min. Le régime
permanent est atteint bien avant $`L^2/D`$ : les écarts s'amortissent en
$`L^2/(\pi^2 D)`$, soit 4 min.

Le flux final calculé, 37 920 W/m², est celui de la loi de Fourier.

## Les preuves

**Sur ce problème**, face à la série de Fourier : l'écart maximal est de 1 °C à
10 s, 0,2 °C à 1 min, 0,03 °C à 5 min, 0,001 °C à 20 min. Il est plus grand au
début, parce que le saut de température au bout est plus fin que la maille.

**Sur des cas simples**, par `diffusion_preuves.py` :

| Vérification | Résultat |
| --- | --- |
| mode $`\sin(\pi x)`$, maille divisée par 2 | erreur divisée par 4,0 (explicite et Crank-Nicolson) |
| le même, schéma implicite pur | erreur divisée par 2,0 seulement |
| explicite, $`r`$ = 0,49 puis 0,51, après 1500 pas | 10⁻², puis 10¹⁷ |
| énergie d'une barre isolée | constante à 2·10⁻¹⁶ près |
| énergie reçue par un flux imposé | 7,500000, attendu 7,5 |

> [!WARNING]
> Pour isoler un bout, on lit souvent `T[0] = T[1]`. Cette écriture perd ou crée
> de l'énergie : 2,6 % sur le même essai. Le point du bord ne représente qu'une
> demi-maille ; le code en fait le bilan.

## Les limites

- **Les pertes par les côtés** sont ignorées. Une vraie barre nue en a : c'est
  souvent le premier désaccord avec l'expérience.
- La diffusivité est uniforme et ne dépend pas de la température.
- Au laboratoire, un bout n'atteint pas 100 °C en un instant.

## À adapter

- Le matériau et les dimensions.
- Un chauffage de puissance connue : `flux(lambda t: 5000, conductivite)`.
- Un bout mesuré : donner à `valeur` une fonction qui interpole les mesures.
- L'inconnue : une concentration obéit à la même équation.

## Bibliographie

1. R. Courant, K. Friedrichs, H. Lewy, *Mathematische Annalen* 100, 32-74
   (1928), [10.1007/BF01448839](https://doi.org/10.1007/BF01448839). La
   stabilité.
2. J. Crank, P. Nicolson, *Mathematical Proceedings of the Cambridge
   Philosophical Society* 43, 50-67 (1947),
   [10.1017/S0305004100023197](https://doi.org/10.1017/S0305004100023197).
   L'algorithme.
3. H. P. Langtangen, S. Linge, *Finite Difference Computing with PDEs*,
   Springer, 2017, chap. 3,
   [10.1007/978-3-319-55456-3](https://doi.org/10.1007/978-3-319-55456-3). En
   accès libre, avec des codes en Python.
