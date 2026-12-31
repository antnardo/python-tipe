# Paysage à travers une boule de verre

On calcule l'image que voit un observateur à travers une boule de verre : le
paysage y est renversé. Le script est `boule.py`.

## Le problème

Une boule d'indice $`n`$ = 1,5 et de rayon $`a`$ = 1 m est posée à $`D`$ = 6 m de
l'œil, et à $`L`$ = 5 m devant un mur de quatre couleurs. À côté, une bille d'acier
réfléchit la lumière. Que voit-on dans chacune ?

`rayons.py` suit un rayon dans un plan, à travers des surfaces données dans
l'ordre. Il suffit pour une lentille, un télescope ou un foyer. Pour une image,
il faut deux choses de plus :

- la **troisième dimension** ;
- chercher **quel objet** le rayon rencontre, car l'ordre n'est pas connu.

C'est ce que fait `rayons3d.py`.

## L'algorithme

Presque aucun rayon émis par le Soleil n'entre dans l'œil. On part donc de l'œil,
avec un rayon par pixel, et l'on remonte la lumière [1]. Le trajet est le même
dans les deux sens : c'est le principe du retour inverse.

À chaque étape [2] :

1. on calcule la distance à tous les objets, et l'on garde le plus proche ;
2. sur une surface mate, on s'arrête : sa couleur est multipliée par son
   éclairement, proportionnel au cosinus de l'angle entre la normale et le
   Soleil ;
3. sur un miroir, on repart dans la direction réfléchie ;
4. sur du verre, on repart dans **deux** directions, et l'on ajoute les deux
   lumières avec les poids $`R`$ et $`1-R`$.

Les formules de Fresnel donnent $`R`$ pour une lumière non polarisée [3] :

```math
R = \frac{1}{2} \left( \frac{n_1 \cos i_1 - n_2 \cos i_2}{n_1 \cos i_1 + n_2 \cos i_2} \right)^2 + \frac{1}{2} \left( \frac{n_2 \cos i_1 - n_1 \cos i_2}{n_2 \cos i_1 + n_1 \cos i_2} \right)^2
```

On s'arrête après huit étapes, ou quand un rayon compte pour moins d'un millième.

## Le code

Une scène est une liste d'objets. La matière est un indice, `MIROIR`, ou une
fonction qui donne la couleur en chaque point :

```python
objets = [
    Plan((0, 0, 0), (0, 0, 1), damier),
    Plan((0, mur, 0), (0, -1, 0), quatre_couleurs),
    Sphere((0, 0, 1), 1.0, n),
    Sphere((2.2, 0.5, 0.7), 0.7, MIROIR),
]
```

La fonction `lumiere` s'appelle elle-même pour chaque rayon réfléchi ou réfracté.
Les 520 000 rayons de l'image sont calculés ensemble, dans des tableaux NumPy, en
une seconde environ.

## Le résultat

![Image calculée, coupe des rayons vue de dessus, et point vu sur le mur](figures/boule.png "La boule échange la gauche et la droite, le haut et le bas ; la bille donne une image droite")

Près de l'axe, la boule est une lentille convergente de focale

```math
f = \frac{n a}{2 (n - 1)}
```

comptée depuis son centre, soit 1,5 m. Un regard incliné de $`\theta`$ atteint donc
le mur à la distance de l'axe

```math
x = \left( D + L - \frac{D L}{f} \right) \theta
```

Le calcul donne $`x = -9\,\theta`$, au lieu de $`11\,\theta`$ sans la boule. Le signe
moins est le **renversement** : les rayons se croisent entre la boule et le mur,
à 2 m du centre.

Loin de l'axe, la courbe s'écarte de la droite : près du bord, la boule montre
une très grande part du mur. On voit aussi le reflet du décor s'y renforcer, car
$`R`$ augmente avec l'angle d'incidence.

## Les preuves

Obtenues par `rayons3d_preuves.py`.

| Vérification | Attendu | Obtenu |
| --- | --- | --- |
| part réfléchie, incidence normale | 0,04 | 0,040000 |
| part réfléchie, angle de Brewster | 0,073964 | 0,073964 |
| traversée de la boule, 1000 rayons, face à `rayons.py` | égalité | écart de 8·10⁻¹⁵ |
| rayon apparent de la boule à 5 m | 0,20136 rad | 0,20136 rad |
| point vu à travers la boule, petit angle | $`-9\,\theta`$ | $`-9{,}00000\,\theta`$ |
| boule dans un ciel uniforme de luminosité 1 | 1 partout | 0,9997 en moyenne |

La dernière vérifie la conservation de l'énergie : toute la lumière finit dans
le ciel, donc une boule de verre doit y être **invisible**. Un rayon arrêté après
$`m`$ étapes a perdu $`(1-R)R^{m-1}`$, au plus 0,049 pour $`m`$ = 8. Le pire pixel vaut
0,962.

## Les limites

- La boule n'a pas d'ombre, et la tache brillante qu'elle devrait concentrer sur
  le sol manque. Il faudrait des rayons partant du Soleil.
- Une surface mate ne reçoit que la lumière du Soleil et une lumière ambiante
  constante, choisie à 0,35. Les couleurs sont donc réalistes, pas mesurables.
- Une seule valeur de $`n`$ : pas de couleurs séparées, donc pas d'arc-en-ciel.
- La diffraction, les interférences et la polarisation sont ignorées.

## À adapter

- Une boule d'eau : $`n`$ = 1,33. Dans l'eau, une bulle d'air est une sphère
  d'indice relatif 1/1,33.
- Mettre de la **couleur** : trois calculs, avec l'indice du rouge, du vert et du
  bleu.
- Comparer à une photo : même distance, même champ, puis mesurer la position
  d'un repère dans les deux images.
- Une autre forme : une classe avec les méthodes `distance` et `normale`.

## Bibliographie

1. A. Appel, « Some techniques for shading machine renderings of solids »,
   *AFIPS Spring Joint Computer Conference*, 37 (1968),
   [10.1145/1468075.1468082](https://doi.org/10.1145/1468075.1468082).
   Partir de l'œil.
2. T. Whitted, « An improved illumination model for shaded display »,
   *Communications of the ACM* 23, 343-349 (1980),
   [10.1145/358876.358882](https://doi.org/10.1145/358876.358882).
   L'algorithme.
3. E. Hecht, *Optique*, 4ᵉ éd., Pearson Education, 2005, ISBN 2-7440-7063-7.
   Les formules de Fresnel et les lentilles épaisses.
