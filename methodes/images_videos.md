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

On découpe une image comme tout tableau : les lignes d'abord, puis les colonnes.

```python
def en_couleurs(image):
    """L'image d'OpenCV, dans l'ordre des couleurs de matplotlib."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


fig, axes = plt.subplots(1, 3, figsize=(10, 3), layout="constrained")
axes[0].imshow(en_couleurs(image))
axes[0].set(title="image entière", xlabel="colonne x", ylabel="ligne y")
axes[1].imshow(en_couleurs(image[50:130, 60:140]), extent=(60, 140, 130, 50))
axes[1].set_title("image[50:130, 60:140]")
axes[2].imshow(image)
axes[2].set_title("sans conversion des couleurs")
plt.show()
```

![Image entière, détail découpé, et couleurs inversées](figures/image_tableau.png "L'axe des y descend ; sans conversion, l'orange devient bleu")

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
axes[0].imshow(en_couleurs(image))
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

Un éclairage uniforme et un fond uni valent mieux que tous les traitements.

## Repérer une couleur

Un objet bien visible en couleur peut disparaître en gris : un rouge vif y est
aussi sombre qu'un fond gris foncé. On trie alors les pixels par **teinte**, dans
la représentation teinte, saturation, valeur (HSV). OpenCV compte la teinte de 0
à 179 : 0 pour le rouge, 60 pour le vert, 120 pour le bleu.

```python
scene = np.full((200, 300, 3), 76, dtype=np.uint8)
cv2.circle(scene, (90, 100), 35, (0, 0, 255), -1)  # rouge
cv2.circle(scene, (210, 100), 35, (0, 130, 0), -1)  # vert
scene = np.clip(scene + hasard.normal(0, 4, scene.shape), 0, 255).astype(np.uint8)

teintes = cv2.cvtColor(scene, cv2.COLOR_BGR2HSV)
# Le rouge est à cheval sur 0 : deux intervalles. Saturation et valeur > 100.
rouge = cv2.inRange(teintes, (0, 100, 100), (10, 255, 255))
rouge |= cv2.inRange(teintes, (170, 100, 100), (179, 255, 255))

fig, axes = plt.subplots(1, 3, figsize=(10, 2.6), layout="constrained")
axes[0].imshow(en_couleurs(scene))
axes[0].set_title("photo")
axes[1].imshow(cv2.cvtColor(scene, cv2.COLOR_BGR2GRAY), cmap="gray", vmin=0, vmax=255)
axes[1].set_title("niveaux de gris")
axes[2].imshow(rouge, cmap="gray")
axes[2].set_title("teinte rouge")
plt.show()
```

![Deux disques, invisibles en gris ; le rouge retrouvé par sa teinte](figures/image_couleur.png "En gris, les deux disques se confondent avec le fond")

Une gommette de couleur vive, absente du reste de la scène, rend le pointage
beaucoup plus sûr.

## Nettoyer une image

Le filtre **médian** remplace chaque pixel par la valeur médiane de ses voisins.
Il enlève les points isolés et garde les bords nets, alors que le filtre gaussien
étale les uns et les autres.

```python
propre = np.full((120, 160), 60, dtype=np.uint8)
cv2.rectangle(propre, (50, 30), (110, 90), 200, -1)
sale = propre.copy()
sale[hasard.random(sale.shape) < 0.04] = 255  # des points blancs
sale[hasard.random(sale.shape) < 0.04] = 0  # des points noirs

essais = {
    "image bruitée": sale,
    "filtre gaussien": cv2.GaussianBlur(sale, (5, 5), 0),
    "filtre médian": cv2.medianBlur(sale, 5),
}
fig, axes = plt.subplots(1, 3, figsize=(10, 2.8), layout="constrained")
for axe, (nom, resultat) in zip(axes, essais.items(), strict=True):
    ecart = np.abs(resultat.astype(float) - propre).mean()
    print(f"{nom} : écart moyen {ecart:.1f}")
    axe.imshow(resultat, cmap="gray", vmin=0, vmax=255)
    axe.set_title(nom)
plt.show()
```

```text
image bruitée : écart moyen 10.0
filtre gaussien : écart moyen 8.8
filtre médian : écart moyen 0.1
```

![Une image bruitée, puis filtrée de deux façons](figures/image_filtres.png "Le filtre médian enlève les points sans flouter les bords")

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

On **dessine toujours le résultat sur l'image** : une erreur se voit tout de suite.

```python
fig, axe = plt.subplots(layout="constrained")
axe.imshow(en_couleurs(image))
for i in range(1, nombre):
    rayon = np.sqrt(mesures[i, cv2.CC_STAT_AREA] / np.pi)
    axe.plot(*centres[i], "k+", markersize=12)
    axe.add_patch(plt.Circle(centres[i], rayon, fill=False, color="red"))
    axe.annotate(f"objet {i}", centres[i] + [0, rayon + 14], color="white", ha="center")
plt.show()
```

![Les deux objets, leur centre et leur contour](figures/image_objets.png "Le cercle de même aire se superpose au bord de chaque objet")

Les valeurs exactes sont (100, 90) et 30, puis (230, 150) et 15. Le centre,
moyenne de centaines de pixels, est connu à mieux qu'un pixel. On écarte les
petites taches en gardant les aires supérieures à une valeur choisie.

L'**échelle** se mesure avec une règle filmée dans le même plan que l'objet.
C'est souvent la première source d'incertitude, avec la perspective.

## Redresser une perspective

Quand l'appareil n'est pas en face, un rectangle devient un quadrilatère et
l'échelle change d'un point à l'autre. Quatre points de positions connues, dans
le plan de l'objet, suffisent pour corriger.

```python
mire = np.full((200, 300), 230, dtype=np.uint8)
for x in range(0, 300, 50):
    for y in range(0, 200, 50):
        if (x + y) // 50 % 2:
            mire[y : y + 50, x : x + 50] = 60
reels = np.float32([[0, 0], [300, 0], [300, 200], [0, 200]])
pointes = np.float32([[60, 40], [270, 15], [300, 215], [25, 170]])  # sur la photo
photo = cv2.warpPerspective(
    mire, cv2.getPerspectiveTransform(reels, pointes), (320, 230), borderValue=120
)

redresser = cv2.getPerspectiveTransform(pointes, reels)
droite = cv2.warpPerspective(photo, redresser, (300, 200))

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), layout="constrained")
axes[0].imshow(photo, cmap="gray")
axes[0].plot(*np.vstack([pointes, pointes[:1]]).T, "r.-")
axes[0].set_title("photo de biais, quatre points repérés")
axes[1].imshow(droite, cmap="gray")
axes[1].set_title("image redressée")
plt.show()
```

![Un damier photographié de biais, puis redressé](figures/image_perspective.png "Après correction, tous les carreaux ont la même taille")

La correction ne vaut que **dans le plan des quatre points** : un objet placé
devant garde une erreur d'échelle.

## Mesurer un interfrange

Sur une figure d'interférences, on fait la moyenne des lignes : le bruit
diminue, et l'on obtient l'éclairement en fonction de $`x`$. Les franges sont ici
parallèles aux colonnes.

```python
from scipy.signal import find_peaks

x = np.arange(400)
interfrange = 23.7  # pixels, la valeur à retrouver
eclairement = 110 * (1 + np.cos(2 * np.pi * (x - 200) / interfrange))
eclairement *= np.exp(-(((x - 200) / 130) ** 2))
franges = np.clip(eclairement + hasard.normal(10, 25, (120, 400)), 0, 255)

profil = franges.mean(axis=0)
pics, _ = find_peaks(profil, distance=15, prominence=20)
pente, _ = np.polyfit(np.arange(len(pics)), pics, 1)
print(f"{len(pics)} franges, interfrange {pente:.1f} pixels")

fig, axes = plt.subplots(2, 1, sharex=True, layout="constrained")
axes[0].imshow(franges, cmap="gray", aspect="auto")
axes[1].plot(x, franges[60], color="0.8", label="une ligne")
axes[1].plot(x, profil, label="moyenne des lignes")
axes[1].plot(pics, profil[pics], "rv", label="maxima")
axes[1].set(xlabel="x (pixels)", ylabel="niveau de gris", ylim=(0, 330))
axes[1].legend(ncols=3, loc="upper center")
plt.show()
```

```text
17 franges, interfrange 23.6 pixels
```

![Franges d'interférences et profil moyen](figures/image_franges.png "La moyenne sur 120 lignes fait ressortir les maxima")

On ajuste une droite sur la position de **toutes** les franges : c'est plus précis
que l'écart entre deux voisines. Une photo saturée (valeurs bloquées à 255) aplatit
les maxima : on réduit alors le temps de pose.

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

```python
pied = distance * np.array([np.cos(normale), np.sin(normale)])
direction = np.array([-np.sin(normale), np.cos(normale)])
bouts = np.array([pied + pas * direction for pas in (-400, 400)])

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), layout="constrained")
for axe in axes:
    axe.imshow(fond, cmap="gray")
axes[1].plot(*bouts.T, color="red", alpha=0.7)
axes[1].set(xlim=(0, 299), ylim=(199, 0))
plt.show()
```

![Un trait interrompu et bruité, puis la droite détectée](figures/image_hough.png "La droite passe par le trait malgré le trou et les points parasites")

La réponse est juste au pas d'angle choisi, 0,25°. Pour une photo, on détecte
d'abord les contours. Le filtre de Canny garde les pixels où le niveau de gris
varie vite.

```python
contours = cv2.Canny(lisse, 50, 150)

fig, axes = plt.subplots(1, 2, figsize=(8, 3), layout="constrained")
axes[0].imshow(lisse, cmap="gray")
axes[1].imshow(contours, cmap="gray")
plt.show()
```

![Image en gris et contours des deux objets](figures/image_contours.png "Seuls les bords des objets restent")

Les deux nombres sont des seuils : on les augmente s'il reste des contours
parasites, on les diminue s'il en manque.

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

Une **chronophotographie** montre tout le mouvement sur une seule image : on garde,
en chaque pixel, la valeur la plus claire de plusieurs vues.

```python
film = cv2.VideoCapture("chute.mp4")
vues = []
while (lecture := film.read())[0]:
    vues.append(lecture[1])
film.release()
superposees = np.max(vues[::6], axis=0)  # une vue sur six, soit 0,1 s

fig, axes = plt.subplots(1, 6, figsize=(9, 5.5), layout="constrained")
for axe, numero in zip(axes, range(0, 41, 10), strict=False):
    axe.imshow(en_couleurs(vues[numero]))
    axe.plot(x[numero], y[numero], "r+", markersize=14)
    axe.set_title(f"t = {t[numero]:.2f} s")
axes[5].imshow(en_couleurs(superposees))
axes[5].set_title("superposition")
for axe in axes:
    axe.set_axis_off()
plt.show()
```

![Cinq vues du film avec la position trouvée, et leur superposition](figures/video_vues.png "La croix rouge suit la balle ; à droite, les écarts croissants montrent l'accélération")

Pour un objet sombre sur fond clair, on remplace `np.max` par `np.min`.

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
