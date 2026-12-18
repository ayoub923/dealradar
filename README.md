# 🚗 dealradar

[![Tests](https://github.com/ayoub923/dealradar/actions/workflows/tests.yml/badge.svg)](https://github.com/ayoub923/dealradar/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

**dealradar** est un package Python gratuit et open source qui répond à une question :
**cette voiture d'occasion est-elle une bonne affaire ?**

Il s'utilise de trois façons : dans une **page web**, en **ligne de commande** ou
directement **en Python**.

![Interface web de dealradar](doc/images/interface.png)

**Sommaire** : [Fonctionnalités](#-fonctionnalités) · [Installation](#-installation) ·
[Interface web](#-interface-web) · [Ligne de commande](#-ligne-de-commande) ·
[Package Python](#-package-python) · [Tests](#-tests) · [Documentation](#-documentation)

## ✨ Fonctionnalités

| Fonctionnalité | Module |
|---|---|
| Estimation du juste prix par machine learning | `prix.py` |
| Verdict : bonne affaire, prix correct, trop cher, offre suspecte | `affaire.py` |
| Défauts connus à vérifier, avec leur source | `defauts.py` |
| Vignette Crit'Air | `critair.py` |
| Prix de la carte grise dans les 18 régions | `frais.py` |
| Coût réel sur plusieurs années | `cout.py` |
| Analyse complète d'une annonce | `analyse.py` |

## 📦 Installation

Python **3.11 ou plus récent** est nécessaire.

**1. Récupérer le projet et créer un environnement virtuel**

```bash
git clone https://github.com/ayoub923/dealradar.git
cd dealradar
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
```

**2. Installer le package**

| Commande | Contenu |
|---|---|
| `pip install -e ".[interface]"` | le package, la ligne de commande et l'interface web |
| `pip install -e .` | la même chose, sans l'interface web |
| `pip install -e ".[dev]"` | tout, avec les outils de test et de documentation |

**3. Vérifier**

```bash
dealradar --version
```

Il est aussi possible d'installer le package sans récupérer le projet :

```bash
pip install "dealradar[interface] @ git+https://github.com/ayoub923/dealradar.git"
```

> 💡 Évitez de placer le projet dans un dossier synchronisé (iCloud, OneDrive) : cela peut
> abîmer l'environnement virtuel et provoquer l'erreur `No module named 'dealradar'`.

## 🎨 Interface web

```bash
dealradar interface
```

La page s'ouvre dans le navigateur, à l'adresse `http://localhost:8501`. Pour l'arrêter,
faire **Ctrl + C** dans le terminal.

1. **À gauche**, remplir l'annonce (marque, modèle, carburant, année, kilométrage, prix) et
   les informations de l'acheteur (région, chevaux fiscaux).
2. **À droite**, le verdict et les chiffres se mettent à jour à chaque changement.

| Onglet | Contenu |
|---|---|
| **Prix du marché** | la voiture placée parmi les annonces du même modèle |
| **Coût sur 5 ans** | achat, carte grise, énergie, entretien et revente |
| **À vérifier** | les défauts connus, avec un conseil et un lien vers la source |

L'interface ne fait aucun calcul elle-même : elle utilise la même fonction que la ligne de
commande, et donne donc les mêmes résultats.

## 💻 Ligne de commande

| Commande | Rôle |
|---|---|
| `dealradar analyse` | analyse complète d'une annonce |
| `dealradar critair` | vignette Crit'Air seule |
| `dealradar entrainer` | entraîne le modèle de prix sur vos propres annonces |
| `dealradar interface` | ouvre l'interface web |
| `dealradar --help` | aide (aussi disponible pour chaque commande) |

### Analyser une annonce

```text
$ dealradar analyse --marque Peugeot --modele 308 --annee 2017 --km 87000 --carburant essence --prix 11490 --region "Île-de-France" --cv 6

🚗 Peugeot 308 · 2017 · 87 000 km · essence
──────────────────────────────────────────────────
💰 Prix demandé        : 11 490 €
📊 Juste prix estimé   : 11 800 € (écart : -2,6 %)
🎯 Verdict             : PRIX CORRECT
🍃 Crit'Air            : 1
📄 Carte grise         : 427 €
💸 Coût réel sur 5 ans : 19 201 €

🔧 À vérifier avant d'acheter :
   - courroie de distribution du moteur 1.2 PureTech (environ 1 700 €)
     Demander la facture de remplacement de la courroie.

Estimations indicatives : elles ne remplacent pas un contrôle du véhicule.
```

La puissance fiscale (`--cv`) se trouve à la case P.6 de la carte grise.

### Connaître la vignette Crit'Air

```text
$ dealradar critair diesel 2009
Vignette Crit'Air : 3
```

### Utiliser de vraies annonces

Les annonces fournies avec le package sont **simulées**. Pour des prix plus réalistes,
entraînez le modèle sur un fichier CSV avec les colonnes `marque`, `modele`, `annee`, `km`,
`carburant` et `prix` :

```bash
dealradar entrainer mes_annonces.csv mon_modele.joblib
```

Ajoutez ensuite `--modele-prix mon_modele.joblib` à la commande `dealradar analyse`.

### Logging

Les commandes `analyse`, `critair` et `entrainer` acceptent deux options :

| Option | Effet |
|---|---|
| `--verbose` | affiche les messages détaillés (niveau INFO) |
| `--log-file FICHIER` | écrit aussi les logs dans un fichier |

## 🐍 Package Python

Une seule fonction fait toute l'analyse :

```python
>>> from dealradar.analyse import analyser
>>> resultat = analyser(
...     marque="Peugeot", modele="308", annee=2017, km=87000,
...     carburant="essence", prix=11490, region="Île-de-France", cv=6,
... )
>>> resultat.affaire.verdict
'PRIX CORRECT'
>>> resultat.cout.carte_grise
427
>>> resultat.defauts[0].titre
'courroie de distribution du moteur 1.2 PureTech'
```

Chaque calcul est aussi utilisable seul :

```python
>>> from dealradar.critair import critair
>>> critair("diesel", 2009)
3
>>> from dealradar.frais import prix_carte_grise
>>> prix_carte_grise("Bretagne", 5, 2020)
313.76
>>> from dealradar.affaire import juger_affaire
>>> juger_affaire(9000, 10000).verdict
'BONNE AFFAIRE'
```

| Fonction | Rôle |
|---|---|
| `analyse.analyser` | analyse complète |
| `prix.estimer_prix` | juste prix d'une voiture |
| `affaire.juger_affaire` | écart et verdict |
| `defauts.defauts_connus` | liste des défauts à vérifier |
| `critair.critair` | vignette Crit'Air |
| `frais.prix_carte_grise` | prix de la carte grise |
| `cout.cout_reel` | coût réel sur plusieurs années |
| `journal.configurer_logging` | affiche ou enregistre les logs |

Le package n'affiche aucun log par défaut. Pour les activer :

```python
>>> from dealradar.journal import configurer_logging
>>> logger = configurer_logging("WARNING")  # ou "INFO", avec fichier="dealradar.log"
```

## 🧪 Tests

```bash
python -m pytest
```

Cette commande lance les **tests unitaires** (dossier `tests/`) et les **tests de
documentation** (les exemples `>>>` des docstrings). Ils tournent aussi sur GitHub à chaque
pull request, sous Linux et Windows, avec Python 3.11 à 3.14.

## 📚 Documentation

```bash
sphinx-apidoc -f -o doc/source/api src
sphinx-build -b html doc/source doc/_build/html
```

Puis ouvrir `doc/_build/html/index.html` dans un navigateur.

## 🗂️ Structure du projet

```text
dealradar/
├── pyproject.toml           # configuration du package
├── README.md
├── LICENSE
├── src/dealradar/           # code du package
│   ├── analyse.py           # rassemble tous les calculs
│   ├── prix.py  affaire.py  defauts.py  critair.py  frais.py  cout.py
│   ├── donnees.py           # chargement des annonces
│   ├── journal.py           # configuration du logging
│   ├── cli.py               # ligne de commande
│   ├── interface.py         # interface web
│   └── data/                # annonces, tarifs, défauts et coûts
├── tests/                   # tests unitaires
├── doc/                     # documentation Sphinx
├── outils/                  # script qui génère les annonces d'exemple
└── .github/workflows/       # tests automatiques sur GitHub
```

## ⚠️ Limites

- Les annonces d'exemple sont **simulées** : les prix estimés sont des ordres de grandeur.
- Avec ces annonces, **15 modèles** de voitures sont connus. Les autres demandent
  d'entraîner le modèle sur vos données.
- Un défaut affiché ne touche que certains moteurs : c'est un **point à vérifier**.
- Les tarifs de carte grise et les prix des carburants sont ceux de **2026**.
- Le coût réel ne compte ni l'assurance ni les réparations imprévues.

## 📊 Sources des données

| Donnée | Source |
|---|---|
| Tarifs de carte grise | [Service-Public](https://www.service-public.gouv.fr/particuliers/actualites/A18021) |
| Kilométrage annuel moyen | [SDES](https://www.statistiques.developpement-durable.gouv.fr/40-millions-de-voitures-en-circulation-en-france-au-1er-janvier-2026) |
| Entretien moyen | [Groupama](https://www.groupama.fr/assurance-auto/conseils/cout-entretien/) |
| Défauts connus | lien dans chaque fiche de `defauts.json` |

## 👥 Auteurs

Projet réalisé en binôme dans le cadre du cours de Packaging Python
(M2 MLSD, Université Paris Cité) :

- **Ayoub ERRAHMANI** : [@ayoub923](https://github.com/ayoub923)
- **Samuel DARMALINGON** : [@samdmlg](https://github.com/samdmlg)

Chaque fonctionnalité a été développée sur sa propre branche, puis ajoutée avec une pull
request.

## 📄 Licence

Distribué sous licence [MIT](LICENSE).
