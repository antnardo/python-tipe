# Mesures au laboratoire

On trace un diagramme de Bode, on lit une carte Arduino, on exploite une image
thermique.

## Diagramme de Bode

Les mesures d'un filtre sont les amplitudes d'entrée et de sortie et le
déphasage, à chaque fréquence. On les compare au modèle.

```python
import matplotlib.pyplot as plt
import numpy as np

# Mesures (simulées ici) : filtre RC passe-bas
hasard = np.random.default_rng(0)
f = np.array([20, 50, 100, 200, 500, 1e3, 2e3, 5e3, 1e4, 2e4])  # Hz
fc = 1 / (2 * np.pi * 1e4 * 15e-9)  # R = 10 kΩ, C = 15 nF


def transfert(f, fc):
    """Fonction de transfert complexe d'un passe-bas d'ordre 1."""
    return 1 / (1 + 1j * f / fc)


entree = 2.0  # V
sortie = entree * abs(transfert(f, fc)) * hasard.normal(1, 0.02, len(f))
phase = np.degrees(np.angle(transfert(f, fc))) + hasard.normal(0, 2, len(f))

# Tracé
fin = np.logspace(1, 4.7, 300)
modele = transfert(fin, fc)
fig, (haut, bas) = plt.subplots(2, 1, sharex=True, layout="constrained")
haut.semilogx(f, 20 * np.log10(sortie / entree), "k+", label="mesures")
haut.semilogx(fin, 20 * np.log10(abs(modele)), label=f"modèle, fc = {fc:.0f} Hz")
haut.set(ylabel="gain (dB)")
haut.legend()
bas.semilogx(f, phase, "k+")
bas.semilogx(fin, np.degrees(np.angle(modele)))
bas.set(xlabel="f (Hz)", ylabel="phase (°)", yticks=[-90, -45, 0])
for axe in (haut, bas):
    axe.grid(alpha=0.3, which="both")
plt.show()
print(f"gain à fc : {20 * np.log10(abs(transfert(fc, fc))):.2f} dB")
```

```text
gain à fc : -3.01 dB
```

![Diagramme de Bode d'un filtre RC, mesures et modèle](figures/bode.png "Mesures en croix, modèle en trait plein")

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
[66.9 65.2 63.4 61.6]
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
