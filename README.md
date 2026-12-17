# 🚗 dealradar

[![Tests](https://github.com/ayoub923/dealradar/actions/workflows/tests.yml/badge.svg)](https://github.com/ayoub923/dealradar/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

**dealradar** est un package Python gratuit et open source qui aide à acheter une
voiture d'occasion en toute connaissance de cause.

Cette version calcule la **vignette Crit'Air** d'un véhicule, indispensable pour savoir
s'il pourra circuler dans les zones à faibles émissions (ZFE) des grandes villes. Elle
s'utilise en **ligne de commande** ou depuis **Python**.

## ✨ Fonctionnalités

| Fonctionnalité | État |
|---|---|
| Package Python installable (`pip install`) | ✅ |
| Calcul de la vignette Crit'Air | ✅ |
| Interface en ligne de commande (`dealradar`) | ✅ |
| Logging configurable (terminal et fichier) | ✅ |
| Tests unitaires et tests de documentation | ✅ |
| Tests automatiques sur GitHub (Linux et Windows) | ✅ |
| Documentation Sphinx | ✅ |

## 📦 Installation

Python **3.11 ou plus récent** est nécessaire.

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
pip install -e .                 # utilisation
pip install -e ".[dev]"          # + outils de développement (tests, documentation)
```

4. Vérifier l'installation :

```bash
dealradar --version
```

> 💡 **macOS** : évitez de placer le projet dans un dossier synchronisé par iCloud
> (Documents, Bureau). iCloud peut abîmer l'environnement virtuel et provoquer
> l'erreur `No module named 'dealradar'`.

## 💻 Utilisation en ligne de commande

```text
$ dealradar critair diesel 2009
Vignette Crit'Air : 3

$ dealradar critair essence 2015
Vignette Crit'Air : 1

$ dealradar critair électrique
Vignette Crit'Air : 0

$ dealradar critair diesel 1995
Véhicule non classé : il n'a droit à aucune vignette Crit'Air.
```

Carburants acceptés : `essence`, `diesel`, `électrique`, `hydrogène`, `gpl`, `gnv`,
`hybride`, `hybride rechargeable`… (majuscules et accents indifférents).

| Commande | Rôle |
|---|---|
| `dealradar critair CARBURANT [ANNEE]` | calcule la vignette Crit'Air |
| `dealradar --help` | affiche l'aide |
| `dealradar critair --help` | aide détaillée de la commande |
| `dealradar --version` | affiche la version |

### Logging

| Option | Effet |
|---|---|
| `--verbose` | affiche les messages détaillés (niveau INFO) |
| `--log-file FICHIER` | écrit aussi les logs dans un fichier |

```text
$ dealradar critair essence 2015 --verbose --log-file logs/dealradar.log
2026-12-17 10:29:41,869 | INFO     | dealradar.cli | Commande critair : carburant=essence, annee=2015
2026-12-17 10:29:41,869 | INFO     | dealradar.critair | Crit'Air calculée : carburant=essence, année=2015 -> 1
Vignette Crit'Air : 1
```

## 🐍 Utilisation en Python

```python
>>> from dealradar.critair import critair
>>> critair("diesel", 2009)
3
>>> critair("électrique")
0
>>> critair("diesel", 1995) is None    # véhicule non classé
True
```

Pour afficher les logs du package dans un script :

```python
from dealradar.journal import configurer_logging

configurer_logging("INFO", fichier="logs/dealradar.log")
```

Sans cet appel, dealradar n'affiche aucun log (bonne pratique pour une bibliothèque).

## 🧪 Tests

```bash
python -m pytest
```

Cette commande lance :

- les **tests unitaires** (`tests/`) : chaque année limite, chaque carburant, les erreurs,
  le logging et la CLI ;
- les **tests de documentation** (doctests) : les exemples `>>>` des docstrings sont
  exécutés et vérifiés.

Les tests tournent aussi **automatiquement sur GitHub** (GitHub Actions) à chaque push et
pull request, sous Linux et Windows, avec Python 3.11 à 3.14.

## 📚 Documentation

La documentation est générée avec **Sphinx** à partir des docstrings :

```bash
cd doc
sphinx-apidoc -f -o source/api/ ../src/
sphinx-build -b html source _build/html
```

Puis ouvrir `doc/_build/html/index.html` dans un navigateur.

## 🗂️ Structure du projet

```text
dealradar/
├── pyproject.toml            # configuration du package
├── README.md                 # ce fichier
├── LICENSE                   # licence MIT
├── src/dealradar/            # code du package
│   ├── __init__.py
│   ├── critair.py            # calcul de la vignette Crit'Air
│   ├── journal.py            # configuration du logging
│   └── cli.py                # interface en ligne de commande
├── tests/                    # tests unitaires
│   ├── test_critair.py
│   └── test_cli.py
├── doc/                      # documentation Sphinx
└── .github/workflows/        # tests automatiques (GitHub Actions)
```

## 🔭 Pistes d'évolution

- estimation du **juste prix** d'une voiture par machine learning ;
- **score de bonne affaire** d'une annonce ;
- **défauts connus** par modèle et **coût réel** sur plusieurs années ;
- calcul du **prix de la carte grise** selon la région.

## 👥 Auteurs

Projet réalisé en binôme dans le cadre du cours de Packaging Python
(M2 MLSD, Université Paris Cité) :

- **Ayoub ERRAHMANI** — [@ayoub923](https://github.com/ayoub923)
- **Samuel DARMALINGON** — [@samdmlg](https://github.com/samdmlg)

Chaque fonctionnalité a été développée sur une branche dédiée, puis relue par l'autre
membre du binôme via une pull request.

## 📄 Licence

Distribué sous licence [MIT](LICENSE).