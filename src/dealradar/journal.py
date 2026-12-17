"""Configuration du logging (journalisation) de dealradar.

Chaque module du package écrit ses messages avec
``logging.getLogger(__name__)``. La fonction :func:`configurer_logging` décide
où ces messages vont (terminal, fichier) et à partir de quel niveau ils
s'affichent.

Par défaut, le package n'affiche rien : c'est l'application qui l'utilise (par
exemple la ligne de commande) qui choisit d'activer les logs.
"""

import logging
from pathlib import Path

FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
"""Format des messages : date, niveau, module et message."""

NIVEAUX = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
"""Niveaux de log acceptés, du plus bavard au plus silencieux."""


def configurer_logging(niveau: str = "WARNING", fichier: str | None = None) -> logging.Logger:
    """Configure les logs du package dealradar.

    Les messages sont affichés dans le terminal et, si ``fichier`` est donné,
    écrits aussi dans ce fichier. Appeler la fonction plusieurs fois remplace
    la configuration précédente.

    Args:
        niveau: Niveau minimal affiché : ``"DEBUG"``, ``"INFO"``,
            ``"WARNING"``, ``"ERROR"`` ou ``"CRITICAL"``.
        fichier: Chemin d'un fichier où écrire aussi les messages.

    Returns:
        Le logger principal du package, nommé ``"dealradar"``.

    Raises:
        ValueError: Si le niveau n'est pas reconnu.

    Examples:
        >>> logger = configurer_logging("ERROR")
        >>> logger.name
        'dealradar'
        >>> logging.getLevelName(logger.level)
        'ERROR'
    """
    niveau = niveau.upper()
    if niveau not in NIVEAUX:
        raise ValueError(f"Niveau de log inconnu : {niveau!r}. Choix possibles : {', '.join(NIVEAUX)}.")

    logger = logging.getLogger("dealradar")
    logger.setLevel(niveau)

    # On enlève les anciens handlers pour ne pas afficher chaque message en double.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    format_log = logging.Formatter(FORMAT)

    terminal = logging.StreamHandler()
    terminal.setFormatter(format_log)
    logger.addHandler(terminal)

    if fichier is not None:
        Path(fichier).parent.mkdir(parents=True, exist_ok=True)
        handler_fichier = logging.FileHandler(fichier, encoding="utf-8")
        handler_fichier.setFormatter(format_log)
        logger.addHandler(handler_fichier)

    logger.debug("Logging configuré : niveau=%s, fichier=%s", niveau, fichier)
    return logger