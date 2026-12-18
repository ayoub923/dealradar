"""Génère le jeu d'annonces d'exemple du package.

Les annonces sont SIMULÉES : elles ne viennent d'aucun site. Le prix part du
prix neuf, baisse avec l'âge et le kilométrage, puis varie un peu au hasard.

Utilisation, depuis la racine du projet :
    python outils/generer_annonces.py
"""

import csv
import random
from pathlib import Path

SORTIE = Path(__file__).parent.parent / "src" / "dealradar" / "data" / "annonces.csv"
NOMBRE = 2000
ANNEE_REFERENCE = 2026

# (marque, modèle, prix neuf approximatif, carburants, première année)
MODELES = [
    ("Peugeot", "208", 20000, ["essence", "diesel"], 2012),
    ("Peugeot", "308", 26000, ["essence", "diesel"], 2008),
    ("Peugeot", "3008", 33000, ["essence", "diesel"], 2009),
    ("Renault", "Clio", 19000, ["essence", "diesel"], 2006),
    ("Renault", "Megane", 25000, ["essence", "diesel"], 2006),
    ("Renault", "Captur", 23000, ["essence", "diesel"], 2013),
    ("Renault", "Zoe", 32000, ["electrique"], 2013),
    ("Citroen", "C3", 17500, ["essence", "diesel"], 2006),
    ("Dacia", "Sandero", 12500, ["essence", "diesel"], 2008),
    ("Dacia", "Duster", 18000, ["essence", "diesel"], 2010),
    ("Volkswagen", "Polo", 20500, ["essence", "diesel"], 2006),
    ("Volkswagen", "Golf", 29000, ["essence", "diesel"], 2006),
    ("Toyota", "Yaris", 20000, ["essence"], 2006),
    ("Ford", "Fiesta", 18500, ["essence", "diesel"], 2006),
    ("Tesla", "Model 3", 45000, ["electrique"], 2019),
]


def generer_annonce(hasard: random.Random) -> dict:
    """Tire au hasard une annonce réaliste."""
    marque, modele, prix_neuf, carburants, premiere_annee = hasard.choice(MODELES)
    carburant = hasard.choice(carburants)
    annee = hasard.randint(premiere_annee, ANNEE_REFERENCE - 1)
    age = ANNEE_REFERENCE - annee

    # Un diesel roule en moyenne plus qu'une essence.
    km_par_an = 18000 if carburant == "diesel" else 12000
    km = round(age * km_par_an * hasard.uniform(0.6, 1.4), -2)

    prix = prix_neuf * 0.91**age                    # environ -9 % par an
    prix *= 1 - 0.25 * (km - age * 14000) / 100000  # kilométrage élevé ou faible
    prix *= hasard.gauss(1, 0.07)                   # état, options, vendeur...

    return {
        "marque": marque,
        "modele": modele,
        "annee": annee,
        "km": int(km),
        "carburant": carburant,
        "prix": int(round(max(prix, 800), -1)),
    }


def main() -> None:
    """Écrit le fichier CSV."""
    hasard = random.Random(42)  # graine fixe : on obtient toujours le même fichier
    annonces = [generer_annonce(hasard) for _ in range(NOMBRE)]
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=list(annonces[0]), lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(annonces)
    print(f"{len(annonces)} annonces écrites dans {SORTIE}")


if __name__ == "__main__":
    main()