# Marche aléatoire et diffusion

Vingt mille marcheurs avancent au hasard, et leur densité suit l'équation de la
diffusion. Le script est `marche.py`.

## Le problème

Un marcheur fait un pas de longueur $`a`$ toutes les durées $`\tau`$, dans une
direction tirée au sort. C'est le modèle le plus simple d'une molécule dans un
gaz, ou d'un grain dans l'eau.

Où est-il après $`N`$ pas ? En moyenne, à son point de départ. Mais le carré de sa
distance vaut en moyenne $`N a^2`$, puisque les pas sont indépendants. C'est la
loi trouvée par Einstein pour le mouvement brownien [1], à deux dimensions :

```math
\langle r^2 \rangle = 4 D t \qquad \text{avec} \quad D = \frac{a^2}{4\tau}
```

## L'algorithme

On tire un angle par marcheur et par pas, puis on additionne les déplacements.
C'est une méthode de **Monte-Carlo** : le résultat est une moyenne sur des
tirages, avec une incertitude qui décroît comme $`1/\sqrt{M}`$ pour $`M`$ marcheurs.

## Le code

Tous les tirages se font d'un coup, sans boucle :

```python
angles = hasard.uniform(0, 2 * np.pi, (nombre_pas, marcheurs))
x = np.cumsum(pas * np.cos(angles), axis=0)
y = np.cumsum(pas * np.sin(angles), axis=0)
carre_moyen = np.mean(x**2 + y**2, axis=1)
```

`cumsum` fait la somme cumulée : `x[k, i]` est l'abscisse du marcheur `i` après
`k + 1` pas. Le générateur part d'une **graine** fixée, `default_rng(1)` : le
même programme redonne les mêmes tirages, donc un résultat vérifiable.

## Le résultat

![Six trajets, étalement et répartition finale](figures/marche.png "Chaque trajet est imprévisible, leur répartition ne l'est pas")

| Nombre de pas | $`\langle r^2 \rangle`$ simulé | Attendu |
| --- | --- | --- |
| 1 | 1,00 m² | 1 m² |
| 10 | 9,97 m² | 10 m² |
| 100 | 99,78 m² | 100 m² |
| 400 | 403,75 m² | 400 m² |

Aller deux fois plus loin demande quatre fois plus de temps. La diffusion est
efficace à petite distance, et très lente à grande.

## Les preuves

- **L'étalement.** L'incertitude-type relative sur $`\langle r^2 \rangle`$ vaut
  $`1/\sqrt{M}`$ = 0,7 %. L'écart à 400 pas est de 0,9 %, soit 1,3
  incertitude-type : il est normal.
- **La répartition.** Après de nombreux pas, la densité doit être la solution de
  l'équation de la diffusion, une gaussienne. La part des marcheurs à moins de
  20 m vaut 0,626, pour 0,632 attendu ; à moins de 40 m, 0,981 pour 0,982.

> [!WARNING]
> Un tirage au sort ne donne jamais exactement la valeur attendue. Un écart ne se
> juge que **comparé à l'incertitude**. Changer la graine jusqu'à obtenir un bel
> accord, c'est tricher.

## Les limites

- Le premier pas a toujours la longueur $`a`$ : la gaussienne n'est valable
  qu'après un grand nombre de pas.
- Les marcheurs s'ignorent. Des molécules serrées se gênent.
- Une vraie molécule fait des pas de longueurs variables, ce qui change $`D`$,
  mais pas la loi en $`\sqrt{t}`$.

## À adapter

- Un courant d'ensemble : ajouter un déplacement constant à chaque pas.
- Un mur, réfléchissant ou absorbant : corriger `x` à chaque pas, avec une
  boucle sur les pas.
- Une mesure : suivre au microscope des grains dans l'eau, tracer
  $`\langle r^2 \rangle`$ selon $`t`$, et en tirer $`D`$.

## Bibliographie

1. A. Einstein, *Annalen der Physik* 322, 549-560 (1905),
   [10.1002/andp.19053220806](https://doi.org/10.1002/andp.19053220806). En
   allemand.
2. P. O. J. Scherer, *Computational Physics*, 3ᵉ éd., Springer, 2017, § 17.2,
   [10.1007/978-3-319-61088-7](https://doi.org/10.1007/978-3-319-61088-7). Les
   marches aléatoires.
