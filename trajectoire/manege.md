# Référentiel tournant

On suit une bille sur un plateau tournant, puis la chute d'un objet dévié par la
rotation de la Terre. Le script est `manege.py`, les fonctions sont dans
`trajectoire.py`.

## Le problème

Un plateau tourne à $`\Omega`$ = 1,5 rad/s. Une bille y glisse sans frottement.
Pour un observateur au sol, aucune force horizontale n'agit : elle va tout
droit. Pour un observateur sur le plateau, elle subit deux forces d'inertie :

```math
\vec F = -2m\, \vec\Omega \wedge \vec v - m\, \vec\Omega \wedge (\vec\Omega \wedge \vec r)
```

La première est la force de Coriolis, la seconde la force centrifuge. Les deux
points de vue doivent donner la même trajectoire.

## L'algorithme

Dans le plateau, on intègre le mouvement avec ces deux forces, par la méthode du
ballon [1].

Depuis le sol, la solution est exacte. On passe d'un repère à l'autre par une
rotation d'angle $`\Omega t`$ :

```math
x' = x \cos\Omega t + y \sin\Omega t \qquad y' = -x \sin\Omega t + y \cos\Omega t
```

La vitesse change aussi : au départ,
$`\vec v_{\text{sol}} = \vec v + \vec\Omega \wedge \vec r`$. Oublier ce terme est
l'erreur la plus fréquente.

## Le code

Les forces d'inertie s'écrivent comme les autres, et s'ajoutent à la liste :

```python
def coriolis(m, omega):
    def force(t, r, v):
        return -2 * m * np.cross(omega, v)

    return force


forces = [coriolis(m, omega), entrainement(m, omega)]
vol = simuler(acceleration(forces, m), r0, v0, duree)
```

## Le résultat

![Trajectoire droite vue du sol, spirale vue du plateau](figures/manege.png "Le point vert est le départ ; les deux calculs se superposent")

Lancée vers le centre, la bille ne l'atteint jamais : elle part vers la droite,
puis s'éloigne en spirale. Vue du sol, elle avait dès le départ la vitesse du
plateau.

La même force agit sur un objet lâché sans vitesse à Paris. De 100 m de haut, il
arrive 14,4 mm à l'est de la verticale.

## Les preuves

- **Manège** : l'écart entre le calcul avec forces d'inertie et le changement de
  coordonnées reste sous 4·10⁻⁹ m, pour un trajet de plusieurs mètres.
- **Chute** : au premier ordre en $`\Omega`$, la déviation vaut
  $`\frac{1}{3} \Omega g \cos\lambda \, (2h/g)^{3/2}`$, où $`\lambda`$ est la
  latitude. La formule et le calcul donnent tous deux 14,44 mm.

## Les limites

- **La chute est calculée sans air.** La traînée allonge la durée de chute, et
  le moindre courant d'air dévie bien plus que quelques millimètres : c'est ce
  qui rend l'expérience difficile.
- La force centrifuge due à la Terre n'est pas ajoutée : elle est **déjà
  comprise** dans la valeur mesurée de $`g`$.
- La rotation est uniforme. Sinon, il faut un terme de plus,
  $`-m\, \dot{\vec\Omega} \wedge \vec r`$.

## À adapter

- Un frottement sur le plateau : une force $`-\alpha \vec v`$, où $`\vec v`$ est la
  vitesse **par rapport au plateau**.
- Un pendule de Foucault : un rappel $`-m\omega_0^2 \vec r`$ dans le plan
  horizontal, et la force de Coriolis avec $`\Omega \sin\lambda`$.
- Une expérience : filmer une bille sur un plateau de tourne-disque avec une
  caméra fixée au plateau, puis pointer sa trajectoire avec la fiche
  `images_videos.md` du dossier `methodes`.

## Bibliographie

1. J. R. Dormand, P. J. Prince, « A family of embedded Runge-Kutta formulae »,
   *Journal of Computational and Applied Mathematics* 6, 19-26 (1980),
   [10.1016/0771-050X(80)90013-3](https://doi.org/10.1016/0771-050X%2880%2990013-3).
   L'algorithme.
2. A. Persson, « How do we understand the Coriolis force? », *Bulletin of the
   American Meteorological Society* 79, 1373-1385 (1998),
   [10.1175/1520-0477(1998)079<1373:HDWUTC>2.0.CO;2](https://doi.org/10.1175/1520-0477%281998%29079%3C1373%3AHDWUTC%3E2.0.CO%3B2).
   L'interprétation physique, et ses pièges.
3. A. P. French, « The deflection of falling objects », *American Journal of
   Physics* 52, 199 (1984), [10.1119/1.13686](https://doi.org/10.1119/1.13686).
   La déviation vers l'est.
