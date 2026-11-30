from pathlib import Path
from PIL import Image

image = Image.open("refs/poison_sheet.png").convert("RGBA")
dossier = Path("assets/spell/poison_splash")
dossier.mkdir(exist_ok=True)

colonnes = 4
lignes = 2

for ligne in range(lignes):
    for colonne in range(colonnes):
        gauche = colonne * image.width // colonnes
        haut = ligne * image.height // lignes
        droite = (colonne + 1) * image.width // colonnes
        bas = (ligne + 1) * image.height // lignes

        frame = image.crop((gauche, haut, droite, bas))
        numero = ligne * colonnes + colonne
        frame.save(dossier / f"poison_{numero}.png")