# Traitement d'un signal

On passe d'une acquisition bruitée à une fréquence, une dérivée ou un signal
filtré, sans rien inventer.

## Avant de traiter

- **Garder les mesures brutes**, et traiter une copie.
- **Tracer le signal brut** d'abord. Un point aberrant ou une saturation s'y
  voient.
- **Tracer le résultat sur le brut** : un filtre trop fort s'y voit aussi.

Le signal de cette fiche est fabriqué, donc connu : deux sinusoïdes à 50 Hz et
120 Hz, et du bruit.

```python
import matplotlib.pyplot as plt
import numpy as np

hasard = np.random.default_rng(0)
fe, duree = 1000, 0.5  # fréquence d'échantillonnage (Hz), durée (s)
t = np.arange(0, duree, 1 / fe)
propre = 1.0 * np.sin(2 * np.pi * 50 * t) + 0.4 * np.sin(2 * np.pi * 120 * t)
signal = propre + hasard.normal(0, 0.3, len(t))
print(len(t), "points")
```

```text
500 points
```

## Spectre

```python
def spectre(signal, fe):
    """Fréquences (Hz) et amplitudes des sinusoïdes d'un signal réel."""
    fenetre = np.hanning(len(signal))
    amplitudes = 2 * abs(np.fft.rfft(signal * fenetre)) / fenetre.sum()
    return np.fft.rfftfreq(len(signal), 1 / fe), amplitudes


f, a = spectre(signal, fe)
for cible in [50, 120]:
    print(f"à {cible} Hz : amplitude {a[np.argmin(abs(f - cible))]:.2f}")
print(f"écart entre deux fréquences : {f[1]:.0f} Hz")

fig, (haut, bas) = plt.subplots(2, 1, layout="constrained")
haut.plot(t, signal, linewidth=0.8)
haut.set(xlabel="t (s)", ylabel="u (V)")
bas.plot(f, a)
bas.set(xlabel="f (Hz)", ylabel="amplitude (V)")
plt.show()
```

```text
à 50 Hz : amplitude 0.99
à 120 Hz : amplitude 0.42
écart entre deux fréquences : 2 Hz
```

![Signal bruité et son spectre, avec deux pics](figures/signal_spectre.png "Le bruit cache les sinusoïdes dans le temps, pas dans le spectre")

Deux règles fixent l'acquisition, **avant** la mesure :

- **la durée** $`T`$ fixe la finesse du spectre, $`\Delta f = 1/T`$. Prendre plus de
  points dans la même durée n'y change rien ;
- **la fréquence d'échantillonnage** $`f_e`$ fixe la plus haute fréquence visible,
  $`f_e/2`$.

La fenêtre de Hann amène le signal doucement à zéro aux deux bouts [1]. Sans
elle, une sinusoïde coupée au milieu d'une période étale son pic sur tout le
spectre.

## Repliement

Une fréquence supérieure à $`f_e/2`$ ne disparaît pas : elle apparaît **à une
fausse fréquence**.

```python
f, a = spectre(np.sin(2 * np.pi * 900 * t), fe)
print(f"sinusoïde de 900 Hz, vue à {f[np.argmax(a)]:.0f} Hz")
```

```text
sinusoïde de 900 Hz, vue à 100 Hz
```

Aucun calcul ne peut réparer un repliement. On échantillonne plus vite, ou l'on
filtre avec un circuit, avant la numérisation.

## Fréquence précise

Le maximum du spectre ne donne la fréquence qu'à $`1/T`$ près. Pour une sinusoïde
seule, on ajuste un modèle, en partant de ce maximum :

```python
from scipy.optimize import curve_fit


def sinus(t, a, f, phase):
    return a * np.sin(2 * np.pi * f * t + phase)


mesure = np.sin(2 * np.pi * 47.3 * t) + hasard.normal(0, 0.3, len(t))
f, a = spectre(mesure, fe)
depart = [1, f[np.argmax(a)], 0]
parametres, covariance = curve_fit(sinus, t, mesure, p0=depart)
print(f"spectre : {depart[1]:.0f} Hz")
print(f"ajustement : {parametres[1]:.3f} Hz, u = {np.sqrt(covariance[1, 1]):.3f} Hz")
```

```text
spectre : 48 Hz
ajustement : 47.296 Hz, u = 0.020 Hz
```

La vraie valeur est 47,3 Hz. Le dossier `mesures` détaille l'ajustement et ses
incertitudes.

## Filtrage

Un passe-bas garde ce qui varie lentement. `sosfiltfilt` passe le filtre dans
les deux sens : le signal n'est pas décalé dans le temps.

```python
from scipy.signal import butter, sosfiltfilt

filtre = butter(4, 80, "lowpass", fs=fe, output="sos")  # ordre 4, coupure à 80 Hz
filtre_a_50 = sosfiltfilt(filtre, signal)

fig, axe = plt.subplots(layout="constrained")
axe.plot(t, signal, color="lightgray", label="brut")
axe.plot(t, filtre_a_50, label="filtré à 80 Hz")
axe.plot(
    t, np.sin(2 * np.pi * 50 * t), "k--", linewidth=0.8, label="composante à 50 Hz"
)
axe.set(xlabel="t (s)", ylabel="u (V)", xlim=(0, 0.2))
axe.legend()
plt.show()

milieu = slice(50, -50)
ecart = np.std((filtre_a_50 - np.sin(2 * np.pi * 50 * t))[milieu])
print(f"écart à la composante à 50 Hz : {ecart:.2f} V, pour un bruit de 0.30 V")
```

```text
écart à la composante à 50 Hz : 0.11 V, pour un bruit de 0.30 V
```

![Signal brut, signal filtré et composante attendue](figures/signal_filtre.png "Les bords sont les moins fiables : on les écarte")

Le passage dans les deux sens demande tout le signal : ce n'est pas un filtre en
temps réel. Pour cela, le filtre du premier ordre s'écrit en une ligne par
point : `s += dt / tau * (e - s)`.

## Dérivée

Dériver amplifie le bruit : entre deux points voisins, l'écart dû au bruit est
divisé par un temps très court. Le filtre de Savitzky et Golay [2] ajuste un
petit polynôme sur quelques points voisins, et donne sa dérivée.

```python
from scipy.signal import savgol_filter

t2 = np.arange(0, 1, 0.01)
z = 4.905 * t2**2 + hasard.normal(0, 0.005, len(t2))  # chute, à 5 mm près
directe = np.gradient(z, t2)
lissee = savgol_filter(z, 21, 2, deriv=1, delta=0.01)  # 21 points, degré 2
print(f"erreur sur la vitesse, dérivée directe : {np.std(directe - 9.81 * t2):.2f} m/s")
print(f"erreur sur la vitesse, dérivée lissée  : {np.std(lissee - 9.81 * t2):.2f} m/s")
```

```text
erreur sur la vitesse, dérivée directe : 0.37 m/s
erreur sur la vitesse, dérivée lissée  : 0.03 m/s
```

Encore mieux, quand on connaît la loi : ajuster
$`z = z_0 + v_0 t + \frac{1}{2} g t^2`$ directement, sans dériver.

## Bibliographie

1. F. J. Harris, « On the use of windows for harmonic analysis with the discrete
   Fourier transform », *Proceedings of the IEEE* 66, 51-83 (1978),
   [10.1109/PROC.1978.10837](https://doi.org/10.1109/PROC.1978.10837).
2. A. Savitzky, M. J. E. Golay, « Smoothing and differentiation of data by
   simplified least squares procedures », *Analytical Chemistry* 36, 1627-1639
   (1964), [10.1021/ac60214a047](https://doi.org/10.1021/ac60214a047).
3. [scipy.signal](https://docs.scipy.org/doc/scipy/tutorial/signal.html),
   documentation officielle de SciPy.
