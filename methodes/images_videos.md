# Images et vidéos

On mesure sur une image ou un film : une taille, une position, une trajectoire.
Il faut OpenCV, qui s'installe par `pip install opencv-python`.

## Une image est un tableau

```python
import cv2
import matplotlib.pyplot as plt
import numpy as np

hasard = np.random.default_rng(0)
image = np.full((240, 320, 3), 60, dtype=np.uint8)  # 240 lignes, 320 colonnes
cv2.circle(image, (100, 90), 30, (0, 140, 255), -1)  # centre (x, y), orange
cv2.circle(image, (230, 150), 15, (200, 220, 120), -1)  # bleu clair
bruit = hasard.normal(0, 10, image.shape)
image = np.clip(image + bruit, 0, 255).astype(np.uint8)

cv2.imwrite("photo.png", image)
relue = cv2.imread("photo.png")
print(relue.shape, relue.dtype, relue[90, 100])
```

```text
(240, 320, 3) uint8 [  4 146 255]
```

Trois pièges :

- un point se lit `image[ligne, colonne]`, donc `image[y, x]`, et **$`y`$ va vers
  le bas** ;
- OpenCV range les couleurs dans l'ordre **bleu, vert, rouge**, et matplotlib
  dans l'ordre inverse ;
- les valeurs sont des entiers de 0 à 255, et `250 + 10` y vaut 4. On convertit
  en réels avant tout calcul.

`cv2.imread` renvoie `None` si le fichier n'existe pas, sans autre message. On
enregistre en PNG : le JPEG modifie les valeurs.

## Niveaux de gris et seuil

Pour séparer un objet du fond, on passe en niveaux de gris, puis on choisit un
seuil sur l'**histogramme**. La méthode d'Otsu [1] le choisit seule, entre les
deux bosses.

```python
gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
lisse = cv2.GaussianBlur(gris, (5, 5), 0)
seuil, masque = cv2.threshold(lisse, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
print(f"seuil : {seuil:.0f}")

fig, axes = plt.subplots(1, 3, figsize=(10, 3), layout="constrained")
axes[0].imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
axes[1].hist(lisse.ravel(), bins=60, log=True)
axes[1].axvline(seuil, color="tab:red")
axes[1].set(xlabel="niveau de gris", ylabel="nombre de pixels")
axes[2].imshow(masque, cmap="gray")
plt.show()
```

```text
seuil : 109
```

![Image, histogramme et image seuillée](figures/image_seuil.png "Le seuil sépare le pic du fond de ceux des objets")

Un éclairage uniforme et un fond uni valent mieux que tous les traitements. Et
un objet bien visible en couleur peut disparaître en gris : un rouge vif y est
aussi sombre qu'un fond gris foncé. On travaille alors sur une seule couleur,
`image[:, :, 2]` pour le rouge.

## Position et taille des objets

```python
nombre, _, mesures, centres = cv2.connectedComponentsWithStats(masque)
for i in range(1, nombre):  # le numéro 0 est le fond
    aire = mesures[i, cv2.CC_STAT_AREA]
    x, y = centres[i]
    print(f"centre ({x:.1f}, {y:.1f}), rayon {np.sqrt(aire / np.pi):.1f} pixels")
```

```text
centre (100.0, 90.0), rayon 29.9 pixels
centre (230.0, 150.0), rayon 15.3 pixels
```

Les valeurs exactes sont (100, 90) et 30, puis (230, 150) et 15. Le centre,
moyenne de centaines de pixels, est connu à mieux qu'un pixel. On écarte les
petites taches en gardant les aires supérieures à une valeur choisie.

L'**échelle** se mesure avec une règle filmée dans le même plan que l'objet.
C'est souvent la première source d'incertitude, avec la perspective.

## Détecter une droite

La transformée de Hough [2] cherche la droite qui passe par le plus de points.
Elle résiste au bruit et aux interruptions du trait.

```python
fond = np.zeros((200, 300), dtype=np.uint8)
angle = np.radians(25)
fin = (int(20 + 250 * np.cos(angle)), int(30 + 250 * np.sin(angle)))
cv2.line(fond, (20, 30), fin, 255, 1)
fond[:, 120:140] = 0  # une interruption
fond[hasard.random(fond.shape) < 0.01] = 255  # des points parasites

droites = cv2.HoughLines(fond, 1, np.radians(0.25), 80)
distance, normale = droites[0].ravel()
print(f"inclinaison : {np.degrees(normale) - 90:.2f} degrés, pour 25 demandés")
```

```text
inclinaison : 24.75 degrés, pour 25 demandés
```

La réponse est juste au pas d'angle choisi, 0,25°. Pour une photo, on détecte
d'abord les contours, par `cv2.Canny(gris, 50, 150)`.

## Pointer un objet dans une vidéo

On fabrique ici le film d'une chute, pour connaître la réponse. Sur un vrai
film, seule la seconde moitié du programme sert.

```python
cadence, echelle, g = 60, 200.0, 9.81  # images/s, pixels/m, m/s²

# Fabrication du film
codec = cv2.VideoWriter_fourcc(*"mp4v")
film = cv2.VideoWriter("chute.mp4", codec, cadence, (160, 640))
for n in range(42):
    vue = np.full((640, 160, 3), 40, dtype=np.uint8)
    hauteur = 40 + echelle * g * (n / cadence) ** 2 / 2
    cv2.circle(vue, (80, round(hauteur)), 12, (240, 240, 240), -1)
    film.write(vue)
film.release()


def positions(fichier, aire_min=50):
    """Instants (s) et centres (pixels) de la plus grande tache claire."""
    film = cv2.VideoCapture(fichier)
    cadence = film.get(cv2.CAP_PROP_FPS)
    points, numero = [], 0
    while True:
        lue, vue = film.read()
        if not lue:
            break
        gris = cv2.cvtColor(vue, cv2.COLOR_BGR2GRAY)
        _, masque = cv2.threshold(gris, 128, 255, cv2.THRESH_BINARY)
        nombre, _, mesures, centres = cv2.connectedComponentsWithStats(masque)
        if nombre > 1:
            i = 1 + np.argmax(mesures[1:, cv2.CC_STAT_AREA])
            if mesures[i, cv2.CC_STAT_AREA] >= aire_min:
                points.append([numero / cadence, *centres[i]])
        numero += 1
    film.release()
    return np.array(points).T


t, x, y = positions("chute.mp4")
coefficients = np.polyfit(t, y / echelle, 2)
print(f"{len(t)} positions, g = {2 * coefficients[0]:.2f} m/s²")

fig, axe = plt.subplots(layout="constrained")
axe.plot(t, y / echelle, "k.", label="pointage")
axe.plot(t, np.polyval(coefficients, t), label="parabole ajustée")
axe.set(xlabel="t (s)", ylabel="z vers le bas (m)")
axe.legend()
plt.show()
```

```text
42 positions, g = 9.80 m/s²
```

![Pointage automatique d'une chute et parabole ajustée](figures/video_chute.png "La méthode retrouve g sur un film fabriqué")

Sur un vrai film :

- **vérifier la cadence** : un téléphone annonce parfois 30 images par seconde
  pour un film au ralenti, ou une cadence qui varie. On filme un chronomètre ;
- **raccourcir le temps de pose**, sinon l'objet laisse une traînée ;
- **afficher les positions trouvées** sur quelques images, pour vérifier que
  l'on suit le bon objet.

## Extraire des images

```python
film = cv2.VideoCapture("chute.mp4")
for numero in range(int(film.get(cv2.CAP_PROP_FRAME_COUNT))):
    lue, vue = film.read()
    if lue and numero % 10 == 0:
        cv2.imwrite(f"vue_{numero:04d}.png", vue)
film.release()

from pathlib import Path

print(sorted(chemin.name for chemin in Path(".").glob("vue_*.png")))
```

```text
['vue_0000.png', 'vue_0010.png', 'vue_0020.png', 'vue_0030.png', 'vue_0040.png']
```

## Bibliographie

1. N. Otsu, « A threshold selection method from gray-level histograms », *IEEE
   Transactions on Systems, Man, and Cybernetics* 9, 62-66 (1979),
   [10.1109/TSMC.1979.4310076](https://doi.org/10.1109/TSMC.1979.4310076).
2. R. O. Duda, P. E. Hart, « Use of the Hough transformation to detect lines and
   curves in pictures », *Communications of the ACM* 15, 11-15 (1972),
   [10.1145/361237.361242](https://doi.org/10.1145/361237.361242).
3. [OpenCV : tutoriels Python](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html),
   documentation officielle.
