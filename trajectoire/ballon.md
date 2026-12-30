# Ballon avec effet Magnus

On calcule la trajectoire d'un coup franc, avec la traînée de l'air et la
rotation du ballon. Le script est `ballon.py`.

## Le problème

Un ballon de masse $`m`$ et de rayon $`R`$ part à la vitesse $`\vec v_0`$, en tournant
sur lui-même au vecteur rotation $`\vec\omega`$. Trois forces agissent :

```math
m \frac{\mathrm{d}\vec v}{\mathrm{d}t} = m\vec g - \frac{1}{2}\rho \pi R^2 C_d\, v\, \vec v + 2\pi\rho\, C_n R^3\, \vec\omega \wedge \vec v
```

La deuxième est la traînée, la troisième la force de Magnus. Celle-ci est
perpendiculaire à la vitesse : elle courbe la trajectoire sans travailler.

| Grandeur | Valeur | Origine |
| --- | --- | --- |
| rayon $`R`$ | 10,5 cm | [1], tableau 1 |
| masse $`m`$ | 0,43 kg | [1], densité 74 par rapport à l'air |
| vitesse initiale | 30 m/s | [1], tableau 1 |
| paramètre de rotation $`R\omega/v_0`$ | 0,21, soit 9,5 tours/s | [1], tableau 1 |
| traînée $`C_d`$ | 0,4 | [1], partie 3.1 |
| portance $`C_n`$ | 0,13 | [1], partie 3.2 |

L'angle de tir (12°) et la distance au but (25 m) sont choisis.

## L'algorithme

L'équation est du deuxième ordre. On la ramène au premier ordre en prenant pour
inconnue l'ensemble $`(\vec r, \vec v)`$, dont la dérivée est $`(\vec v, \vec a)`$.

`solve_ivp` l'intègre par une méthode de Runge-Kutta d'ordre 5 [2]. Une seconde
estimation, d'ordre 4, donne l'erreur commise à chaque pas : le pas s'adapte
pour qu'elle reste sous la tolérance choisie. On n'a donc pas de pas à régler,
mais une tolérance, `rtol`. L'arrivée au but est un **événement** : `solve_ivp`
cherche l'instant où la distance au but s'annule, et s'arrête là.

La fiche `equations_differentielles.md` du dossier `methodes` détaille la
tolérance, les événements et le passage au premier ordre.

## Le code

Chaque force est une fonction de $`(t, \vec r, \vec v)`$. Un modèle est une liste
de forces :

```python
p = poids(m)
f = trainee(rho, np.pi * rayon**2, cd)
modeles = {
    "sans air": [p],
    "traînée": [p, f],
    "traînée et Magnus": [p, f, magnus(rho, rayon, omega, cn)],
}
vols = {
    nom: simuler(acceleration(forces, m), [0, 0, 0], v0, 5, arrets)
    for nom, forces in modeles.items()
}
```

`simuler` rend les instants `t`, les positions `r` et les vitesses `v`. La
hauteur est la troisième coordonnée : `vol.r[2]`.

## Le résultat

![Trajectoires du ballon vues de dessus et de côté](figures/ballon.png "Coup franc à 25 m, le but est en noir")

| Modèle | Durée | Écart latéral | Hauteur au but | Vitesse au but |
| --- | --- | --- | --- | --- |
| sans air | 0,85 s | 0 | 1,75 m | 29 m/s |
| traînée | 1,10 s | 0 | 0,25 m | 19 m/s |
| traînée et Magnus | 1,10 s | 2,0 m | 0,22 m | 19 m/s |

La rotation déplace le ballon de 2 m, plus de la moitié d'un demi-but. La
traînée lui prend plus du tiers de sa vitesse : la négliger change tout.

## Les preuves

Obtenues par `trajectoire_preuves.py`, avec `rtol` = 10⁻⁹.

| Vérification | Attendu | Obtenu | Écart relatif |
| --- | --- | --- | --- |
| portée dans le vide, $`v^2 \sin 2\alpha / g`$ | 90,349335 m | 90,349335 m | 10⁻¹⁵ |
| chute avec traînée, $`\frac{V^2}{g} \ln \cosh \frac{gt}{V}`$ | 77,202865 m | 77,202865 m | 2·10⁻¹⁰ |
| sans pesanteur, spirale de [1], éq. 6 | 0,608950 rad | 0,608950 rad | 3·10⁻¹⁰ |
| énergie perdue et travail de la traînée | −130,890338 J | −130,890338 J | 2·10⁻¹¹ |

$`V`$ est la vitesse limite de chute. La troisième ligne teste ensemble la traînée
et l'effet Magnus. La dernière vaut pour le problème complet : c'est elle qu'on
peut garder quand on ajoute une force.

> [!WARNING]
> La tolérance par défaut de `solve_ivp`, 10⁻³, donne sur la chute un écart des
> millions de fois plus grand, 9·10⁻⁴.

## Les limites

- **Le coefficient de traînée.** Ici, le nombre de Reynolds $`2Rv/\nu`$ vaut
  environ 4·10⁵. La traînée d'une sphère chute vers 2·10⁵ [1], et 0,4 est donc
  sans doute trop grand au départ. Avec $`C_d`$ = 0,2, le ballon arrive à 1,1 m de
  hauteur au lieu de 0,2 m. C'est la première source d'erreur, bien avant le
  calcul.
- **La rotation** est supposée constante pendant le vol.
- **La portance** $`C_n`$ vient de mesures sur d'autres balles, et varie sans
  doute avec les coutures.
- Ni vent, ni rebond.

## À adapter

- Les paramètres en tête de `ballon.py` : une autre balle, un autre tir.
- L'axe de rotation `omega` : avec une composante selon `y`, le ballon plonge ou
  s'élève.
- Une force de plus, par exemple un vent : la traînée dépend alors de la vitesse
  par rapport à l'air.
- La comparaison à une vidéo : faire varier `cd` et `cn` jusqu'à retrouver les
  positions mesurées.

## Bibliographie

1. G. Dupeux, A. Le Goff, D. Quéré, C. Clanet, « The spinning ball spiral »,
   *New Journal of Physics* 12, 093004 (2010),
   [10.1088/1367-2630/12/9/093004](https://doi.org/10.1088/1367-2630/12/9/093004).
   En accès libre : le modèle, les données, la solution exacte.
2. J. R. Dormand, P. J. Prince, « A family of embedded Runge-Kutta formulae »,
   *Journal of Computational and Applied Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X%2880%2990013-3).
   L'algorithme.
3. C. Clanet, « Sports Ballistics », *Annual Review of Fluid Mechanics* 47,
   455-478 (2015),
   [10.1146/annurev-fluid-010313-141255](https://doi.org/10.1146/annurev-fluid-010313-141255).
   Pour élargir à d'autres sports.
4. J. E. Goff, M. J. Carré, « Trajectory analysis of a soccer ball », *American
   Journal of Physics* 77, 1020-1027 (2009),
   [10.1119/1.3197187](https://doi.org/10.1119/1.3197187). Des trajectoires de
   ballon analysées.
