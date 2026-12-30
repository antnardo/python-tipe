# Une sonde vers Mars

On retrouve le transfert de Hohmann, puis on cherche la date de départ qui mène
vraiment à Mars. Le script est `sonde_mars.py`.

## Le problème

Une sonde quitte l'orbite de la Terre avec un supplément de vitesse $`\Delta v`$,
dans le sens du mouvement, puis se laisse aller. Si les orbites étaient des
cercles de rayons $`r_1`$ et $`r_2`$, dans un même plan, le trajet le plus économe
serait une demi-ellipse tangente aux deux :

```math
\Delta v = \sqrt{\frac{GM}{r_1}} \left( \sqrt{\frac{2 r_2}{r_1 + r_2}} - 1 \right)
```

Mais les vraies orbites sont elliptiques et inclinées, et il faut que Mars soit
au rendez-vous.

## L'algorithme

La sonde est suivie par une méthode de Runge-Kutta d'ordre 8 à **pas
adaptatif**, `DOP853` de `scipy` [1]. Le pas se resserre là où la force varie
vite, donc près d'une planète, ce que la méthode de Verlet à pas fixe ne sait
pas faire.

La recherche se fait en deux temps :

1. on balaie les dates de départ, tous les dix jours, et l'on note la plus
   petite distance à Mars pendant le vol ;
2. on part de la meilleure, et l'on ajuste ensemble la date et $`\Delta v`$ par la
   méthode de Nelder-Mead [2].

Balayer d'abord est indispensable : la seconde étape ne trouve que le creux le
plus proche.

## Le code

```python
def vol(depart, impulsion):
    position, vitesse = position_vitesse("Terre", depart)
    vitesse = vitesse * (1 + impulsion / np.linalg.norm(vitesse))
```

La suite de la fonction intègre le mouvement, calcule la position de Mars aux
mêmes instants, et renvoie la distance entre les deux.

## Le résultat

![Trajet de la sonde et distance minimale selon la date de départ](figures/sonde_mars.png "À droite, le creux est la fenêtre de tir")

| | Orbites circulaires | Vraies orbites |
| --- | --- | --- |
| $`\Delta v`$ | 2945 m/s | 3034 m/s |
| durée | 259 jours | 285 jours |
| départ | n'importe quand | 30 octobre 2026 |

La sonde passe à environ 20 000 km de Mars. En dehors de la fenêtre, qui dure
quelques semaines, elle la manque de dizaines de millions de kilomètres. Il faut
alors attendre la suivante, environ 780 jours plus tard.

## Les preuves

- Avec des orbites circulaires, la sonde lancée à la vitesse de Hohmann atteint
  1,523710 ua, exactement l'orbite visée.
- La méthode adaptative conserve l'énergie à 2·10⁻⁸ près pendant 100 tours, avec
  `rtol = 1e-10`. Avec la valeur par défaut, 10⁻³, l'écart est de 2 % : elle ne
  convient pas.
- On refait le vol en ajoutant l'attraction de Vénus, Mars, Jupiter et Saturne :
  la sonde est déplacée de 60 000 km. C'est peu à l'échelle du trajet, mais
  trois fois la distance de passage : ce passage n'est donc précis qu'à cela
  près.

## Les limites

> [!WARNING]
> Le $`\Delta v`$ calculé est celui qu'il reste **loin de la Terre**. Pour quitter
> une orbite basse, il faut en plus vaincre l'attraction terrestre : le code ne le
> compte pas.

- L'impulsion est supposée instantanée et dans le sens du mouvement. Une vraie
  mission corrige aussi l'inclinaison, et corrige sa route en vol.
- Les positions des planètes sont approchées, voir le billet sur les huit
  planètes.
- Rien ne freine la sonde à l'arrivée.

## À adapter

- La planète visée : Vénus, avec une impulsion négative.
- L'assistance gravitationnelle : faire passer la sonde près de Jupiter, avec
  `systeme`, `ajouter_sonde` et `adaptatif`, et comparer sa vitesse avant et
  après, par rapport au Soleil puis à Jupiter [3].
- La période de recherche : `debut`.

## Bibliographie

1. E. Hairer, S. P. Nørsett, G. Wanner, *Solving Ordinary Differential Equations
   I*, 2ᵉ éd., Springer, 1993,
   [10.1007/978-3-540-78862-1](https://doi.org/10.1007/978-3-540-78862-1).
   L'intégrateur.
2. J. A. Nelder, R. Mead, *The Computer Journal* 7, 308-313 (1965),
   [10.1093/comjnl/7.4.308](https://doi.org/10.1093/comjnl/7.4.308). La
   recherche du minimum.
3. J. A. Van Allen, « Gravitational assist in celestial mechanics: a tutorial »,
   *American Journal of Physics* 71, 448-451 (2003),
   [10.1119/1.1539102](https://doi.org/10.1119/1.1539102).
4. JPL,
   [Approximate Positions of the Planets](https://ssd.jpl.nasa.gov/planets/approx_pos.html).
   Les données.
