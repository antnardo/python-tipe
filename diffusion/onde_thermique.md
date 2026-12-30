# Température du sol au fil de l'année

On calcule jusqu'où les saisons se font sentir sous terre, et avec quel retard.
Le script est `onde_thermique.py`.

## Le problème

La température de surface suit la saison : 12 °C en moyenne, avec une amplitude
de 10 °C. Dans le sol, supposé uniforme :

```math
\frac{\partial T}{\partial t} = D \frac{\partial^2 T}{\partial x^2} \qquad T(0, t) = T_m + A \cos \omega t
```

La diffusivité $`D`$ = 5·10⁻⁷ m²/s est un ordre de grandeur : elle dépend du sol
et de son humidité.

## L'algorithme

C'est celui de la barre chauffée : différences finies et schéma de
Crank-Nicolson [1], avec un pas d'un jour. À 20 m de profondeur, le bord est
isolé.

La condition initiale, un sol à 12 °C partout, est fausse. On calcule donc six
années, et l'on ne garde que la dernière : l'effet du départ a disparu.

## Le code

```python
def surface(t):
    return moyenne + amplitude * np.cos(omega * t)


instants = np.linspace((annees - 1) * annee, annees * annee, 366)
profils = evoluer(depart, x[1], d, instants, jour, valeur(surface), ISOLE)
```

`profils[k, i]` est la température au jour `k` et à la profondeur `x[i]`.
L'amplitude et le retard s'obtiennent en projetant la température d'une année
sur $`\cos\omega t`$ et $`\sin\omega t`$, plutôt qu'en cherchant le maximum à l'œil.

## Le résultat

![Température à quatre profondeurs, et un profil par mois](figures/onde_thermique.png "À 4 m, il fait le plus chaud plus de trois mois après la surface")

La profondeur de pénétration vaut $`\delta = \sqrt{2D/\omega}`$ = 2,24 m.

| Profondeur | Amplitude calculée | Attendue | Retard calculé | Attendu |
| --- | --- | --- | --- | --- |
| 1 m | 6,400 °C | 6,401 °C | 25,9 jours | 25,9 jours |
| 2 m | 4,096 °C | 4,097 °C | 51,9 jours | 51,9 jours |
| 4 m | 1,678 °C | 1,678 °C | 103,7 jours | 103,8 jours |
| 6 m | 0,687 °C | 0,688 °C | 155,6 jours | 155,6 jours |

Une cave à 6 m reste à 12 °C, à moins d'un degré près, toute l'année.

## Les preuves

Le tableau ci-dessus en est une : dans un sol très profond, la solution exacte
est

```math
T = T_m + A\, \mathrm{e}^{-x/\delta} \cos\left(\omega t - \frac{x}{\delta}\right)
```

Trois réglages restent à éprouver, et il faut le refaire si l'on change les
données : la maille et le pas de temps, à diviser par 2 ; la profondeur du bord
isolé, à augmenter ; le nombre d'années. Les vérifications du schéma sont dans
le billet sur la barre.

## Les limites

- Le sol n'est pas uniforme : son humidité change avec la profondeur et la
  pluie.
- L'eau qui s'infiltre transporte de la chaleur, ce que l'équation ignore.
- Le gel absorbe et libère de l'énergie.
- La température du sol en surface n'est pas celle de l'air.

## À adapter

- La période : un jour au lieu d'un an. Il faut alors une maille bien plus fine,
  car $`\delta`$ devient dix-neuf fois plus petit.
- Une température de surface mesurée, à la place du cosinus.
- Le problème inverse : mesurer amplitude et retard à deux profondeurs, et en
  déduire $`D`$.

## Bibliographie

1. J. Crank, P. Nicolson, *Mathematical Proceedings of the Cambridge
   Philosophical Society* 43, 50-67 (1947),
   [10.1017/S0305004100023197](https://doi.org/10.1017/S0305004100023197).
   L'algorithme.
2. H. P. Langtangen, S. Linge, *Finite Difference Computing with PDEs*,
   Springer, 2017, chap. 3,
   [10.1007/978-3-319-55456-3](https://doi.org/10.1007/978-3-319-55456-3). En
   accès libre, avec des codes en Python.
