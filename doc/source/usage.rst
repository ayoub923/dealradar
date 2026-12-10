Utilisation
===========

Installation
------------

Python 3.10 ou plus récent est nécessaire.

Créer et activer un environnement virtuel :

.. code-block:: bash

   python -m venv .venv
   source .venv/bin/activate        # Windows : .venv\Scripts\activate

Installer le package :

.. code-block:: bash

   pip install -e .

Pour installer aussi les outils de développement (tests et documentation) :

.. code-block:: bash

   pip install -e ".[dev]"

Vérifier l'installation
-----------------------

.. code-block:: bash

   python -c "import dealradar; print(dealradar.__version__)"

Générer la documentation
------------------------

Depuis le dossier ``doc/`` :

.. code-block:: bash

   sphinx-apidoc -o source/api/ ../src/
   sphinx-build -b html source build/html

Puis ouvrir ``build/html/index.html`` dans un navigateur.
