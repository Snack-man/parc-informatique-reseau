"""Configuration centralisée du logging pour tout le projet."""

import logging
from pathlib import Path


def configurer_logging(niveau: int = logging.INFO) -> None:
    """Configure le logging vers la console et vers un fichier logs/parc.log."""
    Path("logs").mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=niveau,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("logs/parc.log", encoding="utf-8"),
        ],
    )
