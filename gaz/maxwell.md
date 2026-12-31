# Vitesses et pression d'un gaz

On simule cent disques qui s'entrechoquent, et l'on retrouve la distribution de
Maxwell et la loi des gaz parfaits. Le script est `maxwell.py`.

## Le problème

Des disques durs, tous de même masse $`m`$, sont enfermés dans une boîte carrée.
Ils partent avec la **même vitesse**, dans des directions tirées au sort. Les
chocs entre eux et sur les parois sont élastiques.

À l'équilibre, à deux dimensions, la norme de la vitesse doit suivre la loi de
Maxwell [1] :

```math
f(v) = \frac{m v}{k T}\, \mathrm{e}^{-m v^2 / 2kT} \qquad \text{avec} \quad \frac{1}{2} m \langle v^2 \rangle = kT
```

Et la pression, ici une force par unité de longueur, doit vérifier $`PS = NkT`$ si
les disques sont petits.

## L'algorithme

Entre deux chocs, chaque disque va tout droit. On n'a donc pas besoin de pas de
temps. L'algorithme d'Alder et Wainwright [2] saute de choc en choc :

1. calculer, pour chaque couple de disques et chaque paroi, la date du prochain
   choc ;
2. avancer tous les disques jusqu'à la plus proche ;
3. changer les vitesses des disques concernés, et recommencer.

Deux disques de rayon $`R`$ se touchent quand
$`|\Delta\vec r + \Delta\vec v\, t| = 2R`$ : c'est une équation du second degré en
$`t`$.

La pression vient des chocs sur les parois : chacun apporte une impulsion
$`2 m |v_n|`$.

## Le code

```python
histoire = gaz(rayon=0.01)
equilibre = histoire.v[len(histoire.v) // 5 :]  # sans le début
normes = np.linalg.norm(equilibre, axis=2).ravel()
```

`histoire.v[k, i]` est la vitesse du disque `i` au `k`-ième instant gardé. On
retire le premier cinquième, où l'équilibre n'est pas encore établi.

## Le résultat

![Histogramme des vitesses et pression selon la densité](figures/maxwell.png "À gauche, tous les disques partaient à 1 m/s ; à droite, l'écart au gaz parfait")

| Grandeur | Simulation | Maxwell |
| --- | --- | --- |
| vitesse moyenne / vitesse quadratique | 0,882 | 0,886 |
| $`\langle v^4 \rangle / \langle v^2 \rangle^2`$ | 2,03 | 2 |

Le second rapport valait 1 au départ. Les chocs seuls ont créé la distribution.

| Fraction de surface occupée | $`PS/NkT`$ simulé | Formule de Henderson [3] |
| --- | --- | --- |
| 0,001 | 1,002 | 1,003 |
| 0,008 | 1,016 | 1,016 |
| 0,033 | 1,068 | 1,069 |
| 0,075 | 1,162 | 1,170 |
| 0,136 | 1,318 | 1,344 |

Le gaz peu dense est parfait. Quand il se resserre, la pression dépasse
$`NkT/S`$ : chaque disque dispose de moins de place.

## Les preuves

Obtenues par `gaz_preuves.py`.

| Vérification | Attendu | Obtenu |
| --- | --- | --- |
| énergie et quantité de mouvement, 1000 chocs au hasard | conservées | à 3·10⁻¹⁵ près |
| énergie du gaz après 5000 chocs | conservée | à 7·10⁻¹⁶ près |
| plus petite distance entre deux centres | un diamètre au moins | un diamètre |
| énergies moyennes de disques de masses 5 et 1 | égales | rapport 1 à 10 % près, contre 5 au départ |
| $`PS/NkT`$, disques très petits | 1 | 1,00 |

La quatrième ligne est l'équipartition de l'énergie.

## Les limites

- L'accord avec Henderson se dégrade à forte densité, de 2 % pour la dernière
  valeur. La formule vaut pour un gaz infini, et les parois comptent beaucoup
  avec cent disques. C'est l'explication probable ; pour la prouver, il faudrait
  augmenter le nombre de disques.
- Le résultat fluctue d'une simulation à l'autre. Il faut en faire plusieurs, en
  changeant `graine`, et donner une moyenne avec son incertitude.
- Des disques durs ne s'attirent pas : ce gaz ne se liquéfie pas.
- La durée du calcul croît comme le carré du nombre de disques. Avec cent
  disques, l'exemple prend une quinzaine de secondes.

## À adapter

- Un mélange : donner des masses différentes dans `masses`.
- Une détente : partir de disques rangés dans une moitié de la boîte.
- Un mouvement brownien : un disque bien plus lourd que les autres. Tous ont le
  même rayon, sauf à modifier `dates_entre_disques`.

## Bibliographie

1. J. C. Maxwell, *Philosophical Magazine* 19, 19-32 (1860),
   [10.1080/14786446008642818](https://doi.org/10.1080/14786446008642818).
2. B. J. Alder, T. E. Wainwright, *The Journal of Chemical Physics* 31, 459-466
   (1959), [10.1063/1.1730376](https://doi.org/10.1063/1.1730376). L'algorithme.
3. D. Henderson, *Molecular Physics* 30, 971-972 (1975),
   [10.1080/00268977500102511](https://doi.org/10.1080/00268977500102511). La
   pression des disques durs.
