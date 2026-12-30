# Les huit planètes

On fait tourner les planètes pendant deux siècles, à partir de leurs positions
réelles, et l'on vérifie la troisième loi de Kepler. Le script est
`planetes.py`.

## Le problème

Le Soleil et les huit planètes s'attirent tous mutuellement. Pour chaque corps :

```math
\frac{\mathrm{d}^2 \vec r_i}{\mathrm{d}t^2} = \sum_{j \neq i} G m_j \frac{\vec r_j - \vec r_i}{|\vec r_j - \vec r_i|^3}
```

Les positions et les vitesses de départ viennent des **éléments orbitaux**
publiés par le JPL [1] : demi-grand axe, excentricité, et quatre angles, à une
date donnée. Les produits $`Gm`$ viennent de la même source [2] ; ils sont mieux
connus que $`G`$ et $`m`$ séparément.

## L'algorithme

**Des éléments à la position.** L'angle utile, l'anomalie excentrique $`u`$, se
tire de l'équation de Kepler $`u - e \sin u = M`$, résolue par la méthode de
Newton. Trois rotations placent ensuite l'orbite dans l'espace.

**Le mouvement.** La méthode de Verlet [3], sous sa forme avec les vitesses [4],
avance ainsi à chaque pas $`h`$ :

1. la vitesse, d'un demi-pas : $`\vec v \leftarrow \vec v + \vec a\, h/2`$ ;
2. la position, d'un pas : $`\vec r \leftarrow \vec r + \vec v\, h`$ ;
3. l'accélération, aux nouvelles positions ;
4. la vitesse, d'un second demi-pas.

Elle n'est que d'ordre 2, mais son erreur sur l'énergie oscille au lieu de
grandir [5]. C'est ce qu'il faut pour des milliers de tours.

## Le code

```python
gm, r0, v0 = systeme(ELEMENTS, 0)
t, r, v = verlet(gm, r0, v0, duree, pas, tous_les)
```

`systeme` prépare le Soleil, à l'indice 0, et les planètes demandées. `r[k, i]`
est la position du corps `i` à l'instant `t[k]`.

## Le résultat

![Orbites des quatre planètes proches et des quatre lointaines](figures/planetes.png "Les points marquent les positions au 1er janvier 2000")

| Planète | Période | $`T^2/a^3`$ (ans²/ua³) |
| --- | --- | --- |
| Mercure | 0,241 an | 1,003 |
| Vénus | 0,615 an | 1,001 |
| Terre | 1,000 an | 1,000 |
| Mars | 1,881 an | 1,000 |
| Jupiter | 11,86 ans | 0,998 |
| Saturne | 29,24 ans | 0,986 |
| Uranus | 83,74 ans | 0,993 |
| Neptune | 164,6 ans | 0,996 |

La troisième loi de Kepler est vérifiée à mieux que 1,5 % près. Elle n'est
exacte que pour une planète seule : les géantes se perturbent entre elles.

## Les preuves

**Sur ce problème.** L'énergie totale varie de 3·10⁻⁶ en valeur relative, sans
dériver. On compare aussi les positions, dix ans plus tard, à celles que donnent
directement les éléments du JPL :

| Pas | Mercure | Terre | Jupiter | Saturne |
| --- | --- | --- | --- | --- |
| 2 jours | 60,7 | 3,9 | 2,9 | 19,7 |
| 1 jour | 16,6 | 1,1 | 3,0 | 19,7 |
| 12 h | 4,2 | 0,3 | 3,0 | 19,7 |
| 6 h | 1,1 | 0,2 | 3,0 | 19,7 |

Écarts en millions de kilomètres. Pour Mercure, l'écart est divisé par 4 à
chaque moitié : c'est l'erreur de calcul, d'ordre 2. Pour Saturne, il ne bouge
pas : il vient des données, des éléments **moyens** que l'on prend pour des
valeurs exactes.

> [!WARNING]
> L'énergie était bien conservée dès le pas d'un jour, et Mercure était pourtant à
> 17 millions de kilomètres de sa place. **Conserver l'énergie ne prouve pas que
> la position est juste.**

**Sur des cas simples**, par `systeme_solaire_preuves.py` :

| Vérification | Résultat |
| --- | --- |
| retour au départ après une période de Kepler, pas divisé par 2 | écart divisé par 4,0 |
| énergie, méthode de Verlet, 100 tours de 200 pas | 2,6·10⁻⁴, sans dérive |
| énergie, méthode d'Euler, 5 tours de 1000 pas | 25 % |
| moment cinétique des huit planètes, un siècle | constant à 5·10⁻¹⁵ près |

## Les limites

- Les éléments sont des moyennes, ajustées de 1800 à 2050. Pour une position
  précise, il faut les éphémérides du JPL [6].
- La relativité est ignorée : l'avance du périhélie de Mercure qu'elle explique
  n'apparaît pas.
- La Terre et la Lune sont confondues en leur centre de masse.

## À adapter

- Les planètes : `systeme(["Terre", "Jupiter"], date(2026, 7, 1))`.
- La masse d'une planète, pour voir l'effet d'un Jupiter dix fois plus lourd.
- D'autres corps, comme les satellites de Jupiter : il suffit de leurs $`Gm`$, de
  leurs positions et de leurs vitesses.

## Bibliographie

1. JPL,
   [Approximate Positions of the Planets](https://ssd.jpl.nasa.gov/planets/approx_pos.html),
   table 1.
2. JPL, [Astrodynamic Parameters](https://ssd.jpl.nasa.gov/astro_par.html).
3. L. Verlet, *Physical Review* 159, 98-103 (1967),
   [10.1103/PhysRev.159.98](https://doi.org/10.1103/PhysRev.159.98).
4. W. C. Swope et al., *The Journal of Chemical Physics* 76, 637-649 (1982),
   [10.1063/1.442716](https://doi.org/10.1063/1.442716).
5. E. Hairer, C. Lubich, G. Wanner, *Acta Numerica* 12, 399-450 (2003),
   [10.1017/S0962492902000144](https://doi.org/10.1017/S0962492902000144).
   Pourquoi l'énergie ne dérive pas ; le début est accessible.
6. R. S. Park et al., *The Astronomical Journal* 161, 105 (2021),
   [10.3847/1538-3881/abd414](https://doi.org/10.3847/1538-3881/abd414).
