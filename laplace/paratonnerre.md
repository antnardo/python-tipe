# Effet de pointe

On calcule le champ au-dessus d'une bosse conductrice sous un orage, et on le
compare à une solution exacte. Le script est `paratonnerre.py`.

## Le problème

Sous un nuage d'orage, le champ au sol est à peu près uniforme, de l'ordre de
$`E_0`$ = 10 kV/m. Une bosse conductrice de hauteur $`h`$ = 10 m le déforme. On la
prend en forme de demi-ellipse, vue en coupe et très longue, de demi-largeur
$`b`$ : une colline si $`b`$ est grand, une lame si $`b`$ est petit.

Le potentiel obéit à l'équation de Laplace, avec $`V = 0`$ sur le sol et la bosse.

## L'algorithme

C'est celui du condensateur : une grille, où chaque point libre est la moyenne
de ses voisins, et une résolution directe [1].

Deux choix allègent le calcul. Le plan de symétrie permet de n'en faire que la
moitié : un bord où rien n'est imposé est un miroir. Le nuage est un plan à 80
m, au potentiel $`-E_0 \times 80`$ m, assez loin pour que la bosse ne le gêne pas.

## Le code

La forme du conducteur tient en une ligne :

```python
metal = (x / demi_largeur) ** 2 + (z / hauteur) ** 2 <= 1 + 1e-9
v, impose = np.zeros(metal.shape), metal.copy()
impose[0] = impose[-1] = True
v[-1] = -e0 * hauteur_domaine  # le nuage, négatif : le champ monte
return direct(v, impose), metal
```

## Le résultat

![Champ autour d'une bosse large et d'une bosse étroite](figures/paratonnerre.png "Les équipotentielles se resserrent au sommet, d'autant plus que la bosse est étroite")

Au sommet, la valeur exacte est $`E = E_0 (1 + h/b)`$ : 2 fois $`E_0`$ pour une
demi-largeur de 10 m, 4,3 fois pour 3 m. À l'inverse, le champ est presque nul
au pied de la bosse, qui protège ce qui l'entoure.

## Les preuves

La solution exacte vient d'une transformation conforme. On la compare au calcul,
sur l'axe, à quelques distances du sommet, pour $`b`$ = 3 m :

| Distance au sommet | $`E/E_0`$ exact | Maille 50 cm | Maille 25 cm | Maille 12,5 cm |
| --- | --- | --- | --- | --- |
| 1 m | 2,440 | 2,554 | 2,433 | 2,422 |
| 2 m | 1,926 | 1,920 | 1,912 | 1,923 |
| 5 m | 1,423 | 1,414 | 1,421 | 1,428 |

L'accord est à 1 % près avec les deux mailles les plus fines. Il ne s'améliore
plus ensuite régulièrement : la limite vient de la forme en escalier et du
domaine fini.

Les vérifications de la méthode elle-même sont dans le billet sur le
condensateur.

## Les limites

> [!WARNING]
> **Le champ au sommet même ne se lit pas sur la grille.** Une ellipse dessinée
> sur des carreaux est un escalier, et chaque marche est une petite pointe, avec
> son propre effet de pointe. Affiner la maille n'arrange rien : les marches
> deviennent plus fines et plus pointues. On garde donc le calcul à quelques
> mailles du conducteur, et l'on revient à la formule pour la surface.

- Un vrai paratonnerre est une tige, pas une lame : l'effet est bien plus fort,
  et demande un calcul en 3D ou à symétrie de révolution.
- L'air devient conducteur quand le champ est trop fort, ce que l'équation
  ignore.

## À adapter

- La forme : toute condition sur `x` et `z` convient, par exemple deux bosses,
  pour étudier la protection de l'une par l'autre.
- La distance au bord : la doubler, et vérifier que rien ne change.

## Bibliographie

1. J. W. Demmel et al., *SIAM Journal on Matrix Analysis and Applications* 20,
   720-755 (1999),
   [10.1137/S0895479895291765](https://doi.org/10.1137/S0895479895291765). La
   résolution directe.
2. R. J. LeVeque, *Finite Difference Methods for Ordinary and Partial
   Differential Equations*, SIAM, 2007, chap. 3,
   [10.1137/1.9780898717839](https://doi.org/10.1137/1.9780898717839).
   L'équation de Laplace sur une grille ; plus difficile.
