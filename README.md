# 🚗 dealradar

**dealradar** est un package Python gratuit et open source qui aide à acheter une
voiture d'occasion au bon prix.

À partir des caractéristiques d'une voiture (marque, modèle, année, kilométrage,
carburant…), il permettra de savoir si une annonce est une bonne affaire : estimation
du juste prix par machine learning, défauts connus du modèle, coût réel sur plusieurs
années et vignette Crit'Air.

> 🚧 Projet en cours de développement : cette première version pose la structure du
> package installable. Les fonctionnalités sont ajoutées étape par étape.

## ✨ Fonctionnalités prévues

| Fonctionnalité | État |
|---|---|
| Package Python installable | ✅ fait |
| Vignette Crit'Air d'un véhicule | 🔜 à venir |
| Estimation du juste prix (machine learning) | 🔜 à venir |
| Score de bonne affaire | 🔜 à venir |
| Défauts connus et coût réel | 🔜 à venir |
| Interface en ligne de commande | 🔜 à venir |

## 📦 Installation

Python 3.10 ou plus récent est nécessaire.

1. Récupérer le projet :

```bash
git clone https://github.com/ayoub923/dealradar.git
cd dealradar
```

2. Créer et activer un environnement virtuel :

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
```

3. Installer le package :

```bash
pip install -e .
```

4. Vérifier l'installation :

```bash
python -c "import dealradar; print('dealradar est installé')"
```

> 💡 Sur macOS avec Python 3.13, si l'import échoue avec `No module named 'dealradar'`,
> lancer `chflags -R nohidden .venv` puis réessayer.

## 🗂️ Structure du projet

```text
dealradar/
├── pyproject.toml      # configuration du package
├── README.md           # ce fichier
├── src/
│   └── dealradar/      # code du package
│       └── __init__.py
└── tests/              # tests automatiques
```

## 👥 Auteurs

Projet réalisé en binôme dans le cadre du cours de Packaging Python
(M2 MLSD, Université Paris Cité) :

- **Ayoub ERRAHMANI** — [@ayoub923](https://github.com/ayoub923)
- **Samuel DARMALINGON** — [@samdmlg](https://github.com/samdmlg)