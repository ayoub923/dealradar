Utilisation
===========

Installation
------------

Python 3.11 ou plus récent est nécessaire. Depuis le dossier du projet :

.. code-block:: bash

   python -m venv .venv
   source .venv/bin/activate        # Windows : .venv\Scripts\activate
   pip install -e ".[interface]"

Analyser une annonce
--------------------

.. code-block:: bash

   dealradar analyse --marque Peugeot --modele 308 --annee 2017 --km 87000 --carburant essence --prix 11490 --region "Île-de-France" --cv 6

La puissance fiscale (``--cv``) se trouve à la case P.6 de la carte grise.

Ouvrir l'interface web
----------------------

.. code-block:: bash

   dealradar interface

Utiliser ses propres annonces
-----------------------------

Le fichier CSV doit avoir les colonnes ``marque``, ``modele``, ``annee``,
``km``, ``carburant`` et ``prix``, et au moins 20 annonces complètes.

.. code-block:: bash

   dealradar entrainer mes_annonces.csv mon_modele.joblib

La commande affiche l'erreur moyenne du modèle. Pour l'utiliser, ajouter
``--modele-prix mon_modele.joblib`` à la commande ``dealradar analyse``.

Utiliser le package en Python
-----------------------------

.. code-block:: python

   from dealradar.analyse import analyser, rapport

   resultat = analyser("Peugeot", "308", 2017, 87000, "essence", 11490, "Bretagne", 6)
   print(rapport(resultat))

Toutes les fonctions sont décrites dans la partie :doc:`api/modules`.
