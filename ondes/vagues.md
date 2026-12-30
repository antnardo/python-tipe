# Paquet de vagues

On suit un groupe de vagues en eau profonde, pour voir la différence entre
vitesse de phase et vitesse de groupe. Le script est `vagues.py`, les fonctions
sont dans `ondes.py`.

## Le problème

Quand la profondeur dépasse la moitié de la longueur d'onde environ, les vagues
ont pour relation de dispersion [1] :

```math
\omega^2 = g k + \frac{\gamma}{\rho} k^3
```

avec $`\gamma`$ = 0,073 N/m la tension superficielle de l'eau, et $`\rho`$ sa masse
volumique. Le premier terme domine pour les vagues, le second pour les rides de
quelques millimètres.

Un paquet contient plusieurs longueurs d'onde, qui n'avancent pas à la même
vitesse. Que devient-il ?

## L'algorithme

Une sinusoïde seule est facile à faire avancer : on la multiplie par
$`\mathrm{e}^{-\mathrm{i}\omega(k) t}`$. L'équation étant linéaire, on procède en
trois temps :

1. décomposer le paquet en sinusoïdes, par transformée de Fourier rapide [2] ;
2. faire avancer chacune avec sa propre pulsation ;
3. les additionner, par la transformée inverse.

Il n'y a **pas de pas de temps** : l'instant $`t`$ se calcule d'un coup, sans
erreur accumulée.

## Le code

```python
k = 2 * np.pi * np.fft.fftfreq(len(onde0), dx)
spectre = np.fft.fft(onde0)
omega = pulsation(k)
onde = np.fft.ifft(spectre * np.exp(-1j * omega * t))
```

On ne fournit que la relation de dispersion, `pulsation(k)`. L'onde est complexe
: sa partie réelle est la hauteur de l'eau, son module l'enveloppe.

## Le résultat

![Un paquet de vagues à quatre instants, avec les deux vitesses](figures/vagues.png "En bleu l'eau, en noir l'enveloppe")

L'enveloppe suit la vitesse de groupe. Les crêtes vont deux fois plus vite :
elles naissent à l'arrière du paquet, le traversent, et disparaissent à l'avant.
Le paquet s'étale aussi : sa largeur passe de 8,0 à 10,0 m en une minute.

| Longueur d'onde | Vitesse de phase | Vitesse de groupe | Vitesse mesurée sur le calcul |
| --- | --- | --- | --- |
| 10 m | 3,951 m/s | 1,976 m/s | 1,976 m/s |
| 1 m | 1,250 m/s | 0,625 m/s | 0,625 m/s |
| 1,7 cm | 0,231 m/s | 0,232 m/s | 0,232 m/s |
| 5 mm | 0,316 m/s | 0,449 m/s | 0,448 m/s |

Pour les rides, l'ordre s'inverse. Entre les deux, vers 1,7 cm, les deux
vitesses sont égales, et la vitesse de phase est minimale : 23 cm/s.

## Les preuves

Le tableau est une première preuve : la vitesse du paquet est mesurée sur le
calcul, sans utiliser $`\mathrm{d}\omega/\mathrm{d}k`$.

`ondes_preuves.py` traite aussi un paquet gaussien de relation $`\omega = k^2/2`$,
celui d'une particule quantique libre, dont la solution est connue :

| Grandeur, à $`t`$ = 3 | Attendue | Obtenue |
| --- | --- | --- |
| Centre | 15,000000 | 15,000000 |
| Largeur | 1,802776 | 1,802776 |
| Variation de la norme | 0 | 2·10⁻¹⁶ |

## Les limites

- **L'espace est périodique** : une onde qui sort à droite rentre à gauche. Le
  domaine doit rester plus grand que le trajet.
- **Le problème est linéaire** : les vagues sont supposées petites devant leur
  longueur. Un déferlement est hors de portée.
- **Le milieu est uniforme** : la profondeur ne varie pas. Sinon, il faut un
  schéma en temps, comme celui de la corde.
- Il faut plusieurs points par longueur d'onde, au moins une dizaine pour un
  beau tracé.

## À adapter

- Une profondeur finie $`h`$ : multiplier $`\omega^2`$ par $`\tanh(kh)`$.
- Un autre milieu : une ligne électrique, un plasma, un guide d'ondes, une
  chaîne d'atomes. Seule `pulsation` change.
- Une mesure : filmer une cuve, relever la position de l'enveloppe et celle
  d'une crête, et comparer les deux vitesses.

## Bibliographie

1. H. Lamb, *Hydrodynamics*, 6ᵉ éd., Cambridge University Press, 1932. Les ondes
   de surface, avec et sans tension superficielle.
2. J. W. Cooley, J. W. Tukey, « An algorithm for the machine calculation of
   complex Fourier series », *Mathematics of Computation* 19, 297-301 (1965),
   [10.1090/S0025-5718-1965-0178586-1](https://doi.org/10.1090/S0025-5718-1965-0178586-1).
   La transformée de Fourier rapide.
