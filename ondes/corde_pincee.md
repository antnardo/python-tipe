# Corde pincée

On calcule le mouvement d'une corde de guitare après qu'on l'a lâchée, puis les
harmoniques du son. Le script est `corde_pincee.py`, les fonctions sont dans
`ondes.py`.

## Le problème

Une corde de longueur $`L`$ = 65 cm, fixée aux deux bouts, est écartée de 2 mm en
un point, puis lâchée sans vitesse. Son déplacement $`y(x, t)`$ obéit à l'équation
de D'Alembert :

```math
\frac{\partial^2 y}{\partial t^2} = c^2 \frac{\partial^2 y}{\partial x^2}
```

La célérité $`c`$ est choisie pour que le fondamental, $`c/2L`$, soit à 110 Hz. La
question : pourquoi le son change-t-il selon l'endroit où l'on pince ?

## L'algorithme

On connaît $`y`$ en des points écartés de $`\Delta x`$, à des instants écartés de
$`\Delta t`$. Chaque dérivée seconde est remplacée par une différence entre
voisins, ce qui donne l'instant suivant [1] :

```math
y_i^{n+1} = 2 y_i^n - y_i^{n-1} + r^2 \left(y_{i+1}^n - 2 y_i^n + y_{i-1}^n\right) \qquad \text{avec} \quad r = \frac{c \Delta t}{\Delta x}
```

L'information ne peut pas parcourir plus d'une maille par pas de temps : si
**$`r`$ dépasse 1**, le calcul diverge. C'est la condition de Courant, Friedrichs
et Lewy [1].

Le premier pas est à part, car il faudrait connaître l'instant d'avant. On
l'obtient par un développement limité, avec la vitesse de départ.

## Le code

Deux tranches décalées remplacent la boucle sur les points :

```python
for n in range(1, nombre):
    courbure[1:-1] = y[n, 2:] - 2 * y[n, 1:-1] + y[n, :-2]
    y[n + 1] = 2 * y[n] - y[n - 1] + r**2 * courbure
```

`courbure` reste nulle aux deux bouts : les extrémités ne bougent donc jamais.

Les harmoniques s'obtiennent en projetant la forme de la corde sur chaque mode
propre, $`\sin(n \pi x / L)`$.

## Le résultat

![Formes successives de la corde, et harmoniques selon le point pincé](figures/corde_pincee.png "À gauche, une demi-période ; à droite, les amplitudes relatives")

La corde ne garde pas sa forme de triangle : un segment de pente différente
s'étend, puis se referme de l'autre côté.

Pincée au milieu, elle n'a aucun harmonique pair, car ils ont un nœud à cet
endroit. Pincée au cinquième, il lui manque le cinquième harmonique, mais les
autres sont plus forts : le son est plus riche. C'est l'effet cherché en jouant
près du chevalet.

## Les preuves

`ondes_preuves.py` et l'exemple comparent le calcul à des solutions connues.

| Vérification | Résultat |
| --- | --- |
| Mode propre, 60, 120 puis 240 intervalles, $`r`$ = 0,5 | erreur 3,7·10⁻³, 9,3·10⁻⁴, 2,3·10⁻⁴ |
| Même mode, $`r`$ = 1 | erreur 2·10⁻¹⁵ |
| Corde plate frappée, 200 intervalles | erreur 8·10⁻⁶ |
| Amplitude après 400 pas, $`r`$ = 1,01 au lieu de 1 | 3·10⁴⁴ au lieu de 0,5 |
| Harmoniques de la corde pincée, face à la série de Fourier | à 10⁻⁴ mm près |

L'erreur est divisée par 4 quand la maille est divisée par 2 : le schéma est
d'ordre 2. Pour $`r = 1`$, il est exact. C'est propre à ce problème, en une
dimension et avec une célérité uniforme.

## Les limites

- **Aucun amortissement** : la corde vibre toujours. Une vraie corde perd vite
  ses harmoniques aigus.
- **Aucune raideur** : les harmoniques sont des multiples exacts du fondamental.
  Ceux d'une corde de piano sont un peu plus hauts [2].
- Le son entendu dépend aussi de la caisse, que ce calcul ignore.

## À adapter

- Un frottement : ajouter $`-\alpha\, \partial y / \partial t`$, avec la
  différence $`(y^{n+1} - y^{n-1}) / 2\Delta t`$, puis isoler $`y^{n+1}`$.
- Une corde de deux matériaux : un tableau de célérités. $`r`$ varie alors d'un
  point à l'autre, et son maximum doit rester sous 1.
- Une extrémité que l'on agite : imposer `y[n + 1, 0]` à chaque pas.
- Une comparaison à une mesure : enregistrer le son et calculer son spectre,
  avec la fiche `signaux.md` du dossier `methodes`.

## Bibliographie

1. R. Courant, K. Friedrichs, H. Lewy, « Über die partiellen
   Differenzengleichungen der mathematischen Physik », *Mathematische Annalen*
   100, 32-74 (1928), [10.1007/BF01448839](https://doi.org/10.1007/BF01448839).
   Le schéma et sa stabilité.
2. N. H. Fletcher, T. D. Rossing, *The Physics of Musical Instruments*, 2ᵉ éd.,
   Springer, 1998,
   [10.1007/978-0-387-21603-4](https://doi.org/10.1007/978-0-387-21603-4). Les
   cordes vibrantes, leur raideur et leur amortissement.
