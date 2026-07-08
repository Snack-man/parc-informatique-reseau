"""
Persistance CSV : export de la liste des incidents, avec filtrage par période.
"""

from __future__ import annotations
import csv
import logging
from datetime import datetime
from pathlib import Path

from models.parc import Parc

logger = logging.getLogger(__name__)

_ENTETES = [
    "site", "equipement_nom", "equipement_ip", "incident_id",
    "description", "severite", "statut", "date_creation",
    "date_resolution", "duree_resolution_heures",
]


def exporter_incidents_csv(
    parc: Parc, chemin: str,
    depuis: datetime | None = None, jusqua: datetime | None = None,
) -> int:
    """Exporte les incidents du parc en CSV, filtrés éventuellement par période.

    Returns:
        Le nombre de lignes (incidents) exportées.
    """
    chemin_path = Path(chemin)
    chemin_path.parent.mkdir(parents=True, exist_ok=True)

    lignes = []
    for site in parc.sites:
        for equipement in site.equipements:
            for incident in equipement.incidents:
                if depuis and incident.date_creation < depuis:
                    continue
                if jusqua and incident.date_creation > jusqua:
                    continue
                lignes.append({
                    "site": site.nom,
                    "equipement_nom": equipement.nom,
                    "equipement_ip": equipement.ip,
                    "incident_id": incident.identifiant,
                    "description": incident.description,
                    "severite": incident.severite.value,
                    "statut": incident.statut.value,
                    "date_creation": incident.date_creation.isoformat(),
                    "date_resolution": incident.date_resolution.isoformat() if incident.date_resolution else "",
                    "duree_resolution_heures": incident.duree_resolution_heures() or "",
                })

    try:
        with open(chemin_path, "w", newline="", encoding="utf-8") as fichier:
            writer = csv.DictWriter(fichier, fieldnames=_ENTETES)
            writer.writeheader()
            writer.writerows(lignes)
        logger.info("Export CSV de %d incident(s) vers %s", len(lignes), chemin)
    except OSError as erreur:
        logger.error("Erreur lors de l'export CSV : %s", erreur)
        raise

    return len(lignes)
