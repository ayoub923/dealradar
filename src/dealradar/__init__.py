"""dealradar : assistant gratuit pour évaluer les voitures d'occasion.

Ce package aide à savoir si une annonce de voiture d'occasion est une bonne
affaire : estimation du juste prix, défauts connus, coût réel et vignette
Crit'Air.

Examples:
    >>> import dealradar
    >>> dealradar.__version__
    '0.1.0'
"""

__version__ = "0.1.0"

import logging

# Bonne pratique pour une bibliothèque : par défaut, le package n'affiche
# aucun log. C'est l'application (par exemple la CLI) qui les active.
logging.getLogger(__name__).addHandler(logging.NullHandler())