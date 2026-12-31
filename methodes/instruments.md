# Mesures au laboratoire

On trace un diagramme de Bode, on lit une carte Arduino, on exploite une image
thermique.

## Diagramme de Bode

Les mesures d'un filtre sont les amplitudes d'entrée et de sortie et le
déphasage, à chaque fréquence. On **ajuste** un modèle sur le gain et la phase
ensemble, puis on compare la fréquence de coupure trouvée à celle qu'annoncent les
composants.

```python
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

# Mesures (inventées) d'un filtre RC passe-bas, R = 10 kΩ et C = 15 nF
f = np.array([20, 50, 100, 200, 500, 1e3, 2e3, 5e3, 1e4, 2e4])  # Hz
entree = 2.0  # V
sortie = [2.019, 1.838, 1.946, 1.880, 1.714, 1.356, 0.823, 0.373, 0.187, 0.102]  # V
phase = np.array([-1, -4, -6, -13, -29, -46, -63, -79, -82, -88])  # degrés
gain = np.array(sortie) / entree
u_gain, u_phase = 0.03 * gain, 2.0  # incertitudes-types


def transfert(f, h0, fc):
    """Fonction de transfert complexe d'un passe-bas d'ordre 1."""
    return h0 / (1 + 1j * f / fc)


def gain_et_phase(f, h0, fc):
    """Les deux grandeurs mesurées, bout à bout, en unités de leur incertitude."""
    h = transfert(f, h0, fc)
    return np.concatenate([abs(h) / u_gain, np.degrees(np.angle(h)) / u_phase])


mesures = np.concatenate([gain / u_gain, phase / u_phase])
(h0, fc), covariance = curve_fit(
    gain_et_phase, f, mesures, p0=[1, 1000], sigma=np.ones(20), absolute_sigma=True
)
u_h0, u_fc = np.sqrt(np.diag(covariance))
chi2 = np.sum((mesures - gain_et_phase(f, h0, fc)) ** 2) / (len(mesures) - 2)
print(f"H0 = {h0:.3f}, incertitude-type {u_h0:.3f}")
print(f"fc = {fc:.0f} Hz, incertitude-type {u_fc:.0f} Hz")
print(f"khi-deux réduit : {chi2:.1f}")
print(f"1 / (2 pi R C) = {1 / (2 * np.pi * 1e4 * 15e-9):.0f} Hz")

# Tracé
fin = np.logspace(1, 4.7, 300)
ajuste = transfert(fin, h0, fc)
fig, (haut, bas) = plt.subplots(2, 1, sharex=True, layout="constrained")
haut.semilogx(f, 20 * np.log10(gain), "k+", label="mesures")
haut.semilogx(fin, 20 * np.log10(abs(ajuste)), label=f"ajustement, fc = {fc:.0f} Hz")
haut.set(ylabel="gain (dB)")
haut.legend()
bas.semilogx(f, phase, "k+")
bas.semilogx(fin, np.degrees(np.angle(ajuste)))
bas.set(xlabel="f (Hz)", ylabel="phase (°)", yticks=[-90, -45, 0])
for axe in (haut, bas):
    axe.grid(alpha=0.3, which="both")
plt.show()
```

```text
H0 = 0.965, incertitude-type 0.013
fc = 987 Hz, incertitude-type 20 Hz
khi-deux réduit : 0.9
1 / (2 pi R C) = 1061 Hz
```

![Diagramme de Bode d'un filtre RC, mesures et ajustement](figures/bode.png "Mesures en croix, modèle ajusté en trait plein")

- La courbe ne prouve rien si l'on y met d'avance le `fc` attendu. Ici `fc` vient
  des **mesures**, et le khi-deux réduit, voisin de 1, dit que l'ordre 1 convient.
- L'écart avec 1061 Hz, 74 Hz, dépasse trois fois l'incertitude de l'ajustement. Mais
  des composants à 5 % (R) et 10 % (C) ne donnent `fc` qu'à 70 Hz près environ : les
  deux valeurs sont compatibles.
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
