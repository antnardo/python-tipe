# Mesures au laboratoire

On trace un diagramme de Bode, on lit une carte Arduino, on exploite une image
thermique.

## Diagramme de Bode

Les mesures d'un filtre sont les amplitudes d'entrée et de sortie et le
déphasage, à chaque fréquence. On **ajuste** un modèle sur le gain et la phase
ensemble, puis on compare les paramètres trouvés à ceux qu'annoncent les composants.
Ici, un circuit RLC en passe-bande ; on suppose la sortie prise aux bornes de R.

```python
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

# Mesures faites en TP sur un circuit RLC ; annoncés : 100 Ω, 0,1 H et 100 nF
# fmt: off
f = np.array([  # Hz
    15.61, 38.81, 80.63, 121.6, 156, 256.1, 419.7, 693.4, 1058, 1231, 1438,
    1511, 1568, 1627, 1729, 1893, 2312, 3117, 4707, 7295, 11220, 15000, 18400,
    33590, 69660
])
gain = np.array([  # sortie / entrée
    0.00102, 0.00252, 0.00524, 0.00792, 0.0101, 0.017, 0.0291, 0.0553, 0.122,
    0.197, 0.427, 0.538, 0.555, 0.497, 0.365, 0.239, 0.126, 0.0699, 0.0397,
    0.0238, 0.015, 0.0107, 0.0088, 0.00445, 0.00141
])
phase = np.array([  # degrés
    87.1, 88.2, 88.8, 88.7, 88.9, 88.1, 87.0, 84.6, 78.0, 70.4, 41.3, 16.6,
    -6.7, -27.3, -49.6, -65.1, -77.3, -83.1, -86.1, -87.7, -88.5, -88.9, -87.2,
    -89.2, -85.7
])
# fmt: on
bons = f < 50e3  # à 70 kHz, la sortie est plus petite que le pas de numérisation
u_gain, u_phase = 0.02 * gain[bons], 2.0  # incertitudes-types, estimées


def transfert(f, h0, f0, q):
    """Fonction de transfert complexe d'un passe-bande d'ordre 2."""
    return h0 / (1 + 1j * q * (f / f0 - f0 / f))


def gain_et_phase(f, h0, f0, q):
    """Les deux grandeurs mesurées, bout à bout, en unités de leur incertitude."""
    h = transfert(f, h0, f0, q)
    return np.concatenate([abs(h) / u_gain, np.degrees(np.angle(h)) / u_phase])


mesures = np.concatenate([gain[bons] / u_gain, phase[bons] / u_phase])
# Départ : gain maximal, sa fréquence, f0 / largeur de la résonance
parametres, covariance = curve_fit(
    gain_et_phase,
    f[bons],
    mesures,
    p0=[0.5, 1500, 5],
    sigma=np.ones(len(mesures)),
    absolute_sigma=True,
)
h0, f0, q = parametres
u_h0, u_f0, u_q = np.sqrt(np.diag(covariance))
print(f"H0 = {h0:.3f}, incertitude-type {u_h0:.3f}")
print(f"f0 = {f0:.0f} Hz, incertitude-type {u_f0:.0f} Hz")
print(f"Q  = {q:.2f}, incertitude-type {u_q:.2f}")
r, ell, c = 100, 0.1, 100e-9
print(f"f0 d'après L et C : {1 / (2 * np.pi * np.sqrt(ell * c)):.0f} Hz")
print(f"Q / H0 = {q / h0:.1f}, contre {np.sqrt(ell / c) / r:.1f} d'après R, L et C")

# Tracé
fin = np.logspace(1, 5, 500)
ajuste = transfert(fin, *parametres)
fig, (haut, bas) = plt.subplots(2, 1, sharex=True, layout="constrained")
haut.semilogx(f, 20 * np.log10(gain), "k+", label="mesures")
haut.semilogx(fin, 20 * np.log10(abs(ajuste)), label="ajustement")
haut.set(ylabel="gain (dB)")
haut.legend()
bas.semilogx(f, phase, "k+")
bas.semilogx(fin, np.degrees(np.angle(ajuste)))
bas.set(xlabel="f (Hz)", ylabel="phase (°)", yticks=[-90, -45, 0, 45, 90])
for axe in (haut, bas):
    axe.grid(alpha=0.3, which="both")
plt.show()
```

```text
H0 = 0.561, incertitude-type 0.006
f0 = 1557 Hz, incertitude-type 2 Hz
Q  = 5.51, incertitude-type 0.07
f0 d'après L et C : 1592 Hz
Q / H0 = 9.8, contre 10.0 d'après R, L et C
```

![Diagramme de Bode d'un circuit RLC, mesures et ajustement](figures/bode.png "Mesures en croix, modèle ajusté en trait plein ; le dernier point est écarté")

- Ces mesures sont **réelles** : à chaque fréquence, on a enregistré l'entrée et la
  sortie, puis calculé le gain et la phase.
- Les incertitudes, 2 % et 2°, sont **estimées** d'après la dispersion des résidus.
  Un khi-deux réduit voisin de 1 ne prouverait donc rien.
- Le dernier point est écarté de l'ajustement, et cela se dit. La sortie y vaut
  2,4 mV, pour un pas de numérisation de 5 mV.
- `f0` est 2 % sous la valeur attendue : une tolérance de quelques pour cent sur L et
  C suffit. Mais l'on attendait `Q` = 10 et `H0` = 1. Une résistance $`r`$ en série avec
  R divise les deux par le même facteur, et `Q / H0` ne change pas : c'est ce que
  l'on observe, avec $`r`$ = 78 Ω. C'est sans doute la bobine, à vérifier à l'ohmmètre.
- [tpllg](https://github.com/antnardo/tpllg/blob/master/doc/bode.md) fait cet
  ajustement et ce tracé en deux appels.
- Les fréquences se choisissent en **progression géométrique** : 10, 20, 50,
  100…
- `np.angle` renvoie un angle entre −180° et 180°. À partir de l'ordre 3, la
  courbe saute : `np.unwrap` la recolle.
- Pour une étude automatique, on injecte un bruit ou un créneau, et l'on divise
  les spectres de la sortie et de l'entrée.

## Carte Arduino

L'Arduino envoie une ligne de texte par mesure, sur le port USB. Côté carte :

```cpp
void setup() {
  Serial.begin(115200);
}

void loop() {
  static unsigned long suivant = 0;
  if (millis() >= suivant) {       // une mesure toutes les 20 ms
    suivant += 20;
    Serial.print(millis());
    Serial.print(",");
    Serial.println(analogRead(A0));
  }
}
```

Côté Python, il faut `pip install pyserial`. La fonction reçoit le port déjà
ouvert, ce qui permet de l'essayer sans carte :

```python
def lire(port, nombre):
    """Lit des lignes « temps en ms, valeur » ; renvoie t (s) et les valeurs."""
    mesures = []
    while len(mesures) < nombre:
        ligne = port.readline().decode("ascii", errors="ignore").strip()
        if not ligne:
            raise TimeoutError("la carte n'envoie rien")
        try:
            temps, valeur = ligne.split(",")
            mesures.append([int(temps) / 1000, int(valeur)])
        except ValueError:
            continue  # ligne incomplète : fréquente à l'ouverture du port
    return np.array(mesures).T


import serial

# Port fictif, qui renvoie ce qu'on lui envoie
with serial.serial_for_url("loop://", timeout=1) as port:
    port.write(b"7,51\r\n120,512\r\n140,530\r\n160,549\r\n")
    port.readline()  # la première ligne est souvent coupée : on la jette
    t, valeurs = lire(port, 3)
print(t, (valeurs * 5 / 1023).round(2))
```

```text
[0.12 0.14 0.16] [2.5  2.59 2.68]
```

Avec une vraie carte, seule l'ouverture change :

```py
with serial.Serial("COM3", 115200, timeout=2) as port:  # /dev/ttyACM0 sous Linux
    port.readline()
    t, valeurs = lire(port, 500)
np.savetxt(
    "mesures.csv", np.column_stack([t, valeurs]), delimiter=",", header="t (s),N"
)
```

> [!WARNING]
>
> - Le port ne s'ouvre que dans **un seul** programme à la fois : fermer le
>   moniteur série de l'IDE Arduino.
> - Le temps se mesure **sur la carte**, pas à la réception, qui se fait par
>   paquets.
> - Sur une carte Uno, le convertisseur a 10 bits : un pas vaut 5 V / 1023, soit
>   4,9 mV. Un signal faible s'amplifie d'abord.
>

## Image thermique

Une caméra thermique exporte en général un tableau de températures en CSV, en
plus de l'image colorée. C'est ce tableau qu'il faut : les couleurs d'une photo
dépendent des réglages de l'affichage.

Pour une photo de caméra FLIR, le paquet [flyr](https://pypi.org/project/flyr/)
annonce extraire les températures du fichier image, en kelvins ou en degrés Celsius.
Il n'a pas été essayé ici.

```python
# Tableau simulé : une barre chauffée à gauche, 60 lignes et 80 colonnes
hasard = np.random.default_rng(0)
x = np.arange(80) * 2.5e-3  # m, l'échelle se mesure avec une règle
temperatures = 22 + 45 * np.exp(-x / 0.06) + hasard.normal(0, 0.3, (60, 80))
np.savetxt("camera.csv", temperatures, delimiter=";", fmt="%.2f")

temperatures = np.loadtxt("camera.csv", delimiter=";")
bande = temperatures[25:35]  # dix lignes, au milieu de la barre
profil = bande.mean(axis=0)
print(profil[:4].round(1))

fig, (gauche, droite) = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
image = gauche.imshow(temperatures, cmap="inferno")
gauche.axhspan(25, 35, color="white", alpha=0.3)
fig.colorbar(image, ax=gauche, label="T (°C)")
droite.plot(100 * x, profil, "k.")
droite.set(xlabel="x (cm)", ylabel="T moyenne sur la bande (°C)")
plt.show()
```

```text
[67.1 65.2 63.4 61.8]
```

![Image thermique simulée et profil de température](figures/thermique.png "Moyenner dix lignes réduit le bruit")

La caméra mesure un **rayonnement**, et en déduit une température en supposant
une émissivité. Un métal poli réfléchit son entourage, et donne une valeur
fausse. On le recouvre de peinture mate ou de ruban adhésif, et l'on vérifie un
point avec un thermomètre.

## Bibliographie

1. [pySerial](https://pyserial.readthedocs.io/en/latest/shortintro.html),
   documentation du module.
2. [Arduino : analogRead](https://docs.arduino.cc/language-reference/en/functions/analog-io/analogRead/),
   documentation officielle.
3. M. Vollmer, K.-P. Möllmann, *Infrared Thermal Imaging*, 2ᵉ éd., Wiley-VCH,
   2017, [10.1002/9783527693306](https://doi.org/10.1002/9783527693306).
   Émissivité et sources d'erreur.
